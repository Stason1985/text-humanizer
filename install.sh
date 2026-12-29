#!/usr/bin/env bash
# Установка скилла text-humanizer (S.T.)
set -e
DIR="${1:-$HOME/.claude/skills/text-humanizer}"
mkdir -p "$DIR"
cp -R "$(dirname "$0")/skills/text-humanizer/." "$DIR/"
chmod +x "$DIR/scripts/"*.py 2>/dev/null || true
echo "Установлено в $DIR"
python3 "$DIR/scripts/text_humanizer.py" --demo >/dev/null && echo "Проверка пройдена"
