# Товар вылетает из телефона (Blender)

Вертикальный ролик 1080×1920, 5 секунд: нажатие на экран, из телефона высыпаются фрукты, время замедляется, в кадре остаётся горка. Проверено в Blender 5.3 на GTX 1650.

1. `python assets.py food_apple_01 food_lime_01 lemon food_pomegranate_01`: модели Poly Haven (CC0). Свет: положите `neuer_zollhof.hdr` (Poly Haven, CC0) в `assets/`.
2. `python screen.py`: два экрана телефона, до и после нажатия (нужен pillow).
3. Пробные кадры: `blender -b --factory-startup -P burst.py -- --sim --frames 16,60,149 --scale 40 --out out/test`, затем `python sheet.py out/test`.
4. Все кадры: `blender -b --factory-startup -P burst.py -- --frames 0-149 --out out/burst`.
5. `python finish.py out/burst out/имя.mp4`: звук из ударов физики и сборка. Нужны numpy и папка `chorsu-motion` рядом: из неё берётся ffmpeg. Музыка и звуки лежат в `assets/sound`, в репозиторий они не входят.

Что менять под другой товар: `FRUIT` (модели и размер), `N` (сколько предметов), `speed()` (замедление; та же формула стоит в `finish.py`), цвет `wall`, тексты в `screen.py`. После смены моделей или движения запускайте с `--sim`.

Музыка «Autofahren» и звуки: Mixkit, бесплатная лицензия для соцсетей и рекламы в интернете, не для ТВ и радио.
