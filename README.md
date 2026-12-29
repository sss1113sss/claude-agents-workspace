# Claude Agents Workspace

Восемь агентов [Claude Code](https://claude.com/claude-code) для реальных проектов: YouTube-каналы, исследование торговых стратегий, HTML5-игры, маркетплейс и заявки на гранты.

*Eight Claude Code subagents, written in Russian, for YouTube automation, trading research, HTML5 games, a marketplace and grant applications.*

| Агент | Что делает | Чего не делает сам |
|---|---|---|
| [shorts-producer](.claude/agents/shorts-producer.md) | улучшает сценарии, голос и монтаж роликов | не публикует видео |
| [history-editor](.claude/agents/history-editor.md) | проверяет факты и текст исторических сценариев | не утверждает сценарий |
| [channel-analyst](.claude/agents/channel-analyst.md) | объясняет просмотры, находит темы | не меняет канал |
| [trading-researcher](.claude/agents/trading-researcher.md) | проверяет стратегии по золоту | не торгует |
| [game-developer](.claude/agents/game-developer.md) | делает игры для Яндекс Игр и Google Play | не отправляет в магазин |
| [marketplace-developer](.claude/agents/marketplace-developer.md) | развивает B2B-маркетплейс | не включает оплату без проверки подписи |
| [grants-assistant](.claude/agents/grants-assistant.md) | ищет программы, сроки, проверяет письма | не отправляет заявки |
| [automation-doctor](.claude/agents/automation-doctor.md) | чинит GitHub Actions, ищет утечки ключей | не запускает публикацию |

## Скиллы моушн-графики

В [.claude/skills](.claude/skills) лежат 15 скиллов из набора [Motion Graphics Skill Pack](https://github.com/charlie947/motion-graphics-skills) Чарли Хиллса (лицензия [MIT](.claude/skills/MOTION-GRAPHICS-LICENSE.txt)). Их использует `shorts-producer`.

## Как пользоваться

Откройте эту папку в Claude Code и напишите, например:

- «Пусть channel-analyst разберёт последние 10 роликов Penny»
- «Пусть history-editor проверит факты в новом сценарии»
- «Пусть shorts-producer сделает анимированный график для ролика Ollie»
- «Пусть automation-doctor найдёт, почему вчера не вышел ролик»

Чтобы агенты и скиллы работали во всех папках на компьютере (Windows):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\install.ps1
```

Или дважды щёлкните `install.cmd`.

Если у вас уже есть агент с таким именем, но другим текстом, скрипт сохранит старый файл с окончанием `.bak`. Старый скилл с тем же именем он перенесёт в `.claude\skills-backup`.

## Проверка

```bash
python scripts/check.py          # эта папка
python scripts/check.py ../repo  # другой проект: только ключи и личные файлы
```

Проверка ищет распространённые виды ключей. Она не заменяет внимательный просмотр перед публикацией.

## Для своих проектов

Названия проектов записаны в файлах агентов и в [CLAUDE.md](CLAUDE.md). Замените их на свои.

Агент по торговле нужен для исследований. Это не финансовый совет.
