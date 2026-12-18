#!/usr/bin/env python3
"""Вставляет (или обновляет) виджет голосовых заметок в HTML-файл артефакта.

    python3 ~/.claude/skills/artifact-voice-notes/inject.py /путь/к/странице.html [--remove]
    python %USERPROFILE%\\.claude\\skills\\artifact-voice-notes\\inject.py C:\\путь\\к\\странице.html

Идемпотентно: старый блок между маркерами voice-notes:start/end заменяется свежим.
После вставки страницу надо публиковать с capabilities из SKILL.md.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLOCK = re.compile(r"\n?<!-- voice-notes:start.*?<!-- voice-notes:end -->\n?", re.S)
CAPS = '{"dictation": {}, "user": {}, "db": {"rules": [{"path": "voice_notes", "read": "admin", "write": "admin"}]}}'


def write(page: Path, text: str) -> None:
    # newline="" - без подмены \n на \r\n в Windows
    with page.open("w", encoding="utf-8", newline="") as f:
        f.write(text)


def main() -> int:
    # Консоль Windows может быть не в UTF-8: не падаем на кириллице.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    page = Path(args[0]).expanduser()
    html = page.read_text(encoding="utf-8")
    had = bool(BLOCK.search(html))
    html = BLOCK.sub("\n", html).rstrip("\n") + "\n"
    if "--remove" in sys.argv:
        write(page, html)
        print("виджет убран" if had else "виджета не было")
        return 0
    widget = (HERE / "widget.html").read_text(encoding="utf-8").strip("\n")
    write(page, html + "\n" + widget + "\n")
    print(("виджет обновлён" if had else "виджет вставлен") + f": {page}")
    print("capabilities для публикации (слить с теми, что уже нужны странице):")
    print(CAPS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
