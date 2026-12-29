# Установка text-humanizer

## Вариант 1. skills-инсталлер

```bash
npx -y skills add Stason1985/text-humanizer
```

## Вариант 2. Вручную

```bash
git clone https://github.com/Stason1985/text-humanizer.git
cd text-humanizer
python3 skills/text-humanizer/scripts/text_humanizer.py --demo
```

## Вариант 3. MCP

```json
{
  "mcpServers": {
    "text-humanizer": {"url": "https://spru-skills-mcp.spru.run/mcp/text-humanizer/mcp"}
  }
}
```

## Проверка

```bash
python3 skills/text-humanizer/scripts/text_humanizer.py --help
python3 skills/text-humanizer/scripts/text_humanizer.py --demo
```

Если демо отработало — установка прошла.
