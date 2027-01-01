# Логотип SAID

- `said-light.*` для тёмного фона, `said-dark.*` для светлого, `said-avatar.png` для профиля.
- `.venv/Scripts/python sign.py вход.mp4 выход.mp4` ставит знак в угол и заставку 2,2 секунды со звуком в конец. Ролик должен быть 30 кадров в секунду.
- На светлом фоне белый знак не виден: добавьте `--ink=от-до:dark` (секунды).
- Заставка рисуется в `fiverr-portfolio/src/Logo.tsx` (CardV, CardH), кадры лежат в `card-v` и `card-h`.
- Вход всегда берите без логотипа, иначе знак встанет дважды.
- Записанные звуки Mixkit в репозиторий не входят: без папки `sound` удар создаётся кодом. Первая установка: `python -m venv .venv`, затем `.venv/Scripts/python -m pip install imageio-ffmpeg numpy pillow`.
