---
name: text-humanizer
description: "Чистит текст от AI-примет (RU/EN): пустые вводные, канцелярит, эмодзи, мёртвые лейблы, ровные абзацы. Отчёт: что и почему изменено, токены до/после. Use when you need to remove the neural-network style from an email, post, proposal or landing copy so it reads like a human wrote it. Keywords: text humanizer, ai text cleanup, copy editing."
license: MIT
---

# Text Humanizer — clean AI tics out of text

Deterministic pattern-based cleanup. No external API: the same input always gives the same output,
so the result can be reviewed and repeated.

## When to apply

- The text looks generated: "In conclusion", "it's important to note that", "leverage", "seamlessly".
- You need to shorten the text without losing facts or numbers.
- You are preparing an email, a post, a commercial proposal or a product card.
- Before publishing, the copy must sound human.

Do not apply to: contracts, regulations, formal applications — there the official style is correct.

## Options

```bash
python3 skills/text-humanizer/scripts/text_humanizer.py --input text.md [--lang ru|en|auto] [--report] [--out clean.md]
python3 skills/text-humanizer/scripts/text_humanizer.py --demo
```

- `--input` — file (`.md`, `.txt`); `-` reads stdin.
- `--lang` — dictionary language; `auto` picks by Cyrillic share.
- `--report` — prints a JSON report after the text.
- `--out` — write the cleaned text to a file (stdout otherwise).
- `--demo` — offline sample, reads nothing from disk.

Exit codes: `0` — success, `2` — bad arguments or missing file, `3` — reserved for token budget overrun.

## How it works

1. Read the text and detect the language.
2. Apply rules in order: empty openers → bureaucratic wording → connectives → dead labels → list markers.
3. Drop emoji, collapse extra spaces and blank lines, trim trailing whitespace.
4. Count the edits and estimate tokens before/after.
5. Return the clean text plus (with `--report`) the list of edits with a reason.

## Rules and why

- **Empty openers** carry no meaning but occupy the first line and reveal the generator.
- **Bureaucratic wording** ("является", "осуществляется", "delve", "utilize") is replaced with live
  synonyms. Numbers, names and terms are never touched.
- **Dead labels** ("Result:", "Important:") at the start of a line are removed, the text stays.
- **Emoji** are removed entirely — for messengers and social posts they are added separately, by style.
- **List markers** are normalised to `-` so Markdown renders consistently.

## Limitations

- Dictionary rules only: meaning, facts, numbers and quotes are neither changed nor verified.
- The token estimate is rough (words × 1.3 + chars / 4) — a relative figure, not an API counter.
- The English dictionary is smaller than the Russian one.

## Common mistakes

- Running without `--input` and without `--demo` — argparse fails with exit code `2`.
- Windows: `python3` may be called `python`.
- A line starting with "Important:" loses that word by design — add an exception or edit by hand.
