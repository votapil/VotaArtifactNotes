# VotaArtifactNotes

Голосовые заметки в Claude-артефактах: круглая кнопка микрофона в правом нижнем углу страницы и скилл для Claude Code, который вставляет её перед публикацией и потом разбирает надиктованное.

Читаете отчёт или макет, нажимаете на микрофон, говорите мысль к тому месту, что сейчас на экране. Заметка сама сохраняется в базу артефакта вместе с разделом, цепочкой заголовков, выделенным и видимым текстом. Потом просите Claude «разбери мои заметки к отчёту» — он читает их, делает или задаёт вопрос и отвечает прямо под заметкой.

> Источник правды — приватный репозиторий конфигурации владельца (`VotaConfig`, папка `dotfiles/claude/skills/artifact-voice-notes`). Этот репозиторий — обобщённая копия без личных правил и примеров.

## Что внутри

```
skill/artifact-voice-notes/
  SKILL.md     — инструкция для Claude: когда ставить виджет, как публиковать, как разбирать заметки
  inject.py    — вставляет/обновляет/убирает виджет в HTML-файле (идемпотентно)
  widget.html  — стили и код виджета (один блок между маркерами voice-notes:start/end)
```

## Установка в Claude Code

Скопируйте папку скилла в каталог личных скиллов:

Linux / macOS / WSL:
```bash
mkdir -p ~/.claude/skills
cp -r skill/artifact-voice-notes ~/.claude/skills/
```

Windows (PowerShell):
```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null
Copy-Item -Recurse skill\artifact-voice-notes "$env:USERPROFILE\.claude\skills\"
```

Claude Code подхватит скилл в новой сессии.

## Как вставить виджет

```bash
python3 ~/.claude/skills/artifact-voice-notes/inject.py page.html          # вставить или обновить
python3 ~/.claude/skills/artifact-voice-notes/inject.py page.html --remove # убрать
```

На Windows — `python` вместо `python3`. Нужен Python 3.8+, без зависимостей. Повторный запуск заменяет старый блок свежим.

## Capabilities артефакта

Публикуйте страницу с такими capabilities (слейте с теми, что нужны самой странице; если у неё уже есть правила `db`, добавьте правило `voice_notes` к ним):

```json
{"dictation": {}, "user": {}, "db": {"rules": [{"path": "voice_notes", "read": "admin", "write": "admin"}]}}
```

При первом нажатии на микрофон платформа один раз спросит разрешение на диктовку. Где диктовки нет (мобильные приложения Claude, Safari, Firefox), открывается узкое поле ввода текста. Если база недоступна, заметка ждёт в `localStorage` и уходит при следующем открытии.

Гость без входа в Claude ничего сохранить не может (`db`, `user`, `dictation` у него `null`), поэтому виджет — только для владельца, не для страниц, которые заполняют другие люди.

## Как разбирать заметки

Скажите Claude «проверь заметки артефакта» и дайте ссылку. Он:

1. читает `voice_notes` со `status == "new"` и обычные комментарии артефакта;
2. показывает сводку: раздел → что сказано → что предлагает;
3. выполняет безопасные поручения, остальное — по правилам проекта;
4. закрывает заметку `status: "done"` с коротким `reply` или ставит `status: "question"` с вопросом — ответ виден в списке над микрофоном.

Поля заметки: `text`, `section`, `path`, `selection`, `visible`, `scroll`, `section_end`, `scroll_end`, `created`, `via` (`voice`/`text`), `status`, `reply`, `done_at`.

## Лицензия

MIT, см. [LICENSE](LICENSE).
