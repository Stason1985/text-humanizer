# Text Humanizer — clean AI tics out of text

Cleans text of AI tics (RU/EN): empty openers, bureaucracy, emoji, dead labels. Reports what changed and why, token count before/after.

## Install

```bash
npx -y skills add Stason1985/text-humanizer
```

or manually: copy `skills/text-humanizer` to `~/.claude/skills/text-humanizer/` and run
`python3 skills/text-humanizer/scripts/text_humanizer.py --demo`.

## Usage

The skill is agent instructions plus a ready script: the agent reads `SKILL.md` and runs the script when the task matches.

- CLI: `python3 skills/text-humanizer/scripts/text_humanizer.py --help`
- Offline demo: `python3 skills/text-humanizer/scripts/text_humanizer.py --demo`
- MCP (target endpoint): `https://spru-skills-mcp.spru.run/mcp/text-humanizer/mcp`
- npm: `npx -y text-humanizer-spru`

Example:

```bash
python3 skills/text-humanizer/scripts/text_humanizer.py --input text.md --report --out clean.md
```

## MCP server

- Endpoint: `POST https://spru-skills-mcp.spru.run/mcp/text-humanizer/mcp` (Streamable HTTP)
- Registry name: `io.github.Stason1985/text-humanizer`
- No API key required

## Requirements

Python 3.12, standard library. No network needed: everything runs offline.

## License

MIT © Stas Shakun / S.T.
