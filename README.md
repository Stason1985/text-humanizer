# Text Humanizer — чистка текста от AI-примет

Чистит текст от AI-примет (RU/EN): пустые вводные, канцелярит, эмодзи, мёртвые лейблы. Отчёт: что и почему изменено, токены до/после.

## Установка

```bash
npx -y skills add Stason1985/text-humanizer
```

или вручную: скопируй папку `skills/text-humanizer` в `~/.claude/skills/text-humanizer/` и выполни
`python3 skills/text-humanizer/scripts/text_humanizer.py --demo`.

## Использование

Скилл — это инструкция для агента плюс готовый скрипт. Агент читает `SKILL.md`
и вызывает скрипт, когда задача совпадает с описанием.

- CLI: `python3 skills/text-humanizer/scripts/text_humanizer.py --help`
- Оффлайн-демо: `python3 skills/text-humanizer/scripts/text_humanizer.py --demo`
- MCP (целевой эндпоинт): `https://spru-skills-mcp.spru.run/mcp/text-humanizer/mcp`
- npm: `npx -y text-humanizer-spru`

Пример:

```bash
python3 skills/text-humanizer/scripts/text_humanizer.py --input text.md --report --out clean.md
```

## MCP-сервер

- Endpoint: `POST https://spru-skills-mcp.spru.run/mcp/text-humanizer/mcp` (Streamable HTTP)
- Имя в реестре MCP: `io.github.Stason1985/text-humanizer`
- Авторизация: ключ не требуется

## Требования

Python 3.12, стандартная библиотека. Сеть не нужна: всё работает оффлайн.

## Лицензия

MIT © Stas Shakun / S.T.
