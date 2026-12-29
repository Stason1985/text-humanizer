#!/usr/bin/env python3
"""Text Humanizer — очистка текста от AI-примет (RU/EN), детерминированно и оффлайн.

Использование:
    python3 text_humanizer.py --input text.md [--lang ru|en|auto] [--report] [--out clean.md]
    python3 text_humanizer.py --demo

Только стандартная библиотека Python 3.12. Никаких внешних API и сетевых запросов.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# (regex, замена, причина) — применяются по порядку, регистр учитывается флагом.
RU_RULES: list[tuple[str, str, str]] = [
    (r"(?i)[ \t]*в заключение[,\s]*", " ", "канцелярский хвост «в заключение»"),
    (r"(?i)[ \t]*в итоге[,\s]*", " ", "пустое вводное «в итоге»"),
    (r"(?i)[ \t]*нельзя не отметить[,\s]*", " ", "пустое вводное «нельзя не отметить»"),
    (r"(?i)[ \t]*стоит отметить[,\s]*что[ \t]*", " ", "пустое вводное «стоит отметить, что»"),
    (r"(?i)[ \t]*следует подчеркнуть[,\s]*что[ \t]*", " ", "пустое вводное «следует подчеркнуть»"),
    (r"(?i)[ \t]*в целом[,\s]*", " ", "пустое вводное «в целом»"),
    (r"(?i)[ \t]*кроме того[,\s]*", " ", "пустое вводное «кроме того»"),
    (r"(?i)[ \t]*более того[,\s]*", " ", "пустое вводное «более того»"),
    (r"(?i)[ \t]*таким образом[,\s]*", " ", "связка «таким образом»"),
    (r"(?i)[ \t]*в настоящий момент[,\s]*", " ", "канцелярит «в настоящий момент»"),
    (r"(?i)[ \t]*в современном мире[,\s]*", " ", "шаблонное начало «в современном мире»"),
    (r"(?i)[ \t]*в наши дни[,\s]*", " ", "шаблонное начало «в наши дни»"),
    (r"(?i)[ \t]*имеет место[,\s]*", " происходит ", "канцелярит «имеет место»"),
    (r"(?i)\bосуществляется\b", "проходит", "канцелярит «осуществляется»"),
    (r"(?i)\bявляется\b", "—", "канцелярит «является»"),
    (r"(?i)\bданный\b", "этот", "канцелярит «данный»"),
    (r"(?i)\bданные\b", "сведения", "канцелярит «данные»"),
    (r"(?i)\bдля того чтобы\b", "чтобы", "канцелярит «для того чтобы»"),
    (r"(?i)\bв случае если\b", "если", "канцелярит «в случае если»"),
    (r"(?i)\bпо причине того что\b", "потому что", "канцелярит «по причине того что»"),
    (r"(?i)\bв настоящее время\b", "сейчас", "канцелярит «в настоящее время»"),
    (r"(?i)^[ \t]*(Важно|Результат|Вопрос|Проблема|Решение|Итог)[ \t]*:[ \t]*", "", "мусорный лейбл перед текстом"),
    (r"(?i)^[ \t]*[-–—•][ \t]*", "- ", "нормализация маркеров списка"),
]

EN_RULES: list[tuple[str, str, str]] = [
    (r"(?i)[ \t]*in today's (fast[- ]paced|ever[- ]changing) world[,\s]*", "", "шаблонное начало «In today's fast-paced world»"),
    (r"(?i)[ \t]*it's important to note that[ \t]*", " ", "пустое вводное «It's important to note that»"),
    (r"(?i)[ \t]*it is important to note that[ \t]*", " ", "пустое вводное «It is important to note that»"),
    (r"(?i)[ \t]*at the end of the day[,\s]*", " ", "пустое вводное «At the end of the day»"),
    (r"(?i)[ \t]*when it comes to[ \t]*", " for ", "размытая конструкция «when it comes to»"),
    (r"(?i)[ \t]*in conclusion[,\s]*", " ", "канцелярский хвост «In conclusion»"),
    (r"(?i)[ \t]*furthermore[,\s]*", " ", "канцелярский хвост «Furthermore»"),
    (r"(?i)[ \t]*moreover[,\s]*", " ", "канцелярский хвост «Moreover»"),
    (r"(?i)[ \t]*additionally[,\s]*", " ", "канцелярский хвост «Additionally»"),
    (r"(?i)[ \t]*needless to say[,\s]*", " ", "пустое вводное «Needless to say»"),
    (r"(?i)\bdelve into\b", "look at", "модное слово «delve»"),
    (r"(?i)\bleverage\b", "use", "модное слово «leverage»"),
    (r"(?i)\butilize\b", "use", "модное слово «utilize»"),
    (r"(?i)\bnavigate the (landscape|complexities)\b", "handle", "модная формула «navigate the landscape»"),
    (r"(?i)\ba testament to\b", "proof", "модная формула «a testament to»"),
    (r"(?i)\bseamlessly\b", "smoothly", "модное слово «seamlessly»"),
    (r"(?i)\bin today's digital age[,\s]*", "", "шаблонное начало «In today's digital age»"),
    (r"(?i)^[ \t]*(Important|Result|Question|Problem|Solution|Takeaway)[ \t]*:[ \t]*", "", "мусорный лейбл перед текстом"),
    (r"(?i)\bi hope this helps\b\.?", "", "мусорный хвост «I hope this helps»"),
    (r"(?i)\blet's dive (in|right in)\b", "let's start", "мусорное «Let's dive in»"),
    (r"(?i)^[ \t]*[-–—•][ \t]*", "- ", "нормализация маркеров списка"),
]

EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
MULTISPACE_RE = re.compile(r"[ \t]{2,}")
BLANKLINES_RE = re.compile(r"\n{3,}")


def detect_lang(text: str) -> str:
    cyr = len(re.findall(r"[а-яёА-ЯЁ]", text))
    lat = len(re.findall(r"[a-zA-Z]", text))
    return "ru" if cyr >= lat else "en"


def estimate_tokens(text: str) -> int:
    """Грубая, но детерминированная оценка токенов: слова + символы/4."""
    words = len(re.findall(r"\w+", text))
    return int(words * 1.3 + len(text) / 4)


def humanize(text: str, lang: str) -> tuple[str, list[dict]]:
    rules = RU_RULES if lang == "ru" else EN_RULES
    changes: list[dict] = []
    out = text
    for pattern, repl, reason in rules:
        regex = re.compile(pattern, re.M)

        def _sub(m: re.Match) -> str:
            original = m.group(0)
            if original.strip() == "" and repl.strip() != "":
                return original
            changes.append({"reason": reason, "before": original.strip(), "after": repl.strip()})
            return repl

        out = regex.sub(_sub, out)

    # Эмодзи-мишура: оставляем 0 (в тексте для людей они обычно лишние).
    def _emo(m: re.Match) -> str:
        changes.append({"reason": "эмодзи в тексте", "before": m.group(0), "after": ""})
        return ""

    out = EMOJI_RE.sub(_emo, out)
    out = MULTISPACE_RE.sub(" ", out)
    out = BLANKLINES_RE.sub("\n\n", out)
    out = "\n".join(line.rstrip() for line in out.split("\n")).strip() + "\n"
    out = re.sub(r"(?m)^[ \t]+(?=\S)", "", out)
    return out, changes


DEMO_TEXT = """В заключение, стоит отметить, что в современном мире данные являются ключевым фактором. В итоге, в наши дни нельзя не отметить 🚀 важность данного подхода.

Кроме того, в настоящий момент осуществляется работа, которая имеет место в каждом проекте. Таким образом, мы приходим к выводу.

Результат: решение найдено. Мы рады 😊 помочь!
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="text-humanizer",
        description="Детерминированная чистка текста от AI-примет (RU/EN) с отчётом о правках.",
    )
    ap.add_argument("--input", help="файл с исходным текстом (md/txt); '-' — stdin")
    ap.add_argument("--lang", choices=["ru", "en", "auto"], default="auto", help="язык текста")
    ap.add_argument("--out", help="куда записать очищенный текст (по умолчанию — stdout)")
    ap.add_argument("--report", action="store_true", help="печатать отчёт о правках (JSON)")
    ap.add_argument("--demo", action="store_true", help="офлайн-пример с встроенным текстом")
    args = ap.parse_args(argv)

    if args.demo:
        text = DEMO_TEXT
        lang = "ru"
    elif args.input:
        if args.input == "-":
            text = sys.stdin.read()
        else:
            p = Path(args.input)
            if not p.is_file():
                print(f"Файл не найден: {args.input}", file=sys.stderr)
                return 2
            text = p.read_text(encoding="utf-8")
        lang = args.lang if args.lang != "auto" else detect_lang(text)
    else:
        ap.error("нужен --input или --demo")
        return 2

    clean, changes = humanize(text, lang)
    if args.out:
        Path(args.out).write_text(clean, encoding="utf-8")
    else:
        sys.stdout.write(clean)

    if args.report:
        report = {
            "lang": lang,
            "changes": len(changes),
            "tokens_before": estimate_tokens(text),
            "tokens_after": estimate_tokens(clean),
            "chars_before": len(text),
            "chars_after": len(clean),
            "items": changes,
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
