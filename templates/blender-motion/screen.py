"""Экран телефона: до нажатия и после."""
from PIL import Image, ImageDraw, ImageFont
F = lambda s, b=1: ImageFont.truetype("C:/Windows/Fonts/segoeui%s.ttf" % ("b" if b else ""), s)
for n in (0, 1):
    m = Image.new("RGB", (860, 1800), "#FFF6E6"); d = ImageDraw.Draw(m)
    d.text((70, 170), "Фрукты", font=F(120), fill="#17342F")
    d.text((74, 320), "к вам домой", font=F(62, 0), fill="#4F6761")
    for i, (c, t) in enumerate((("#C6283A", "Гранаты"), ("#F2B705", "Лимоны"), ("#5E9E2E", "Лаймы"), ("#D9482B", "Яблоки"))):
        y = 480 + i * 235
        d.rounded_rectangle((60, y, 800, y + 200), 46, fill="#FFFFFF"); d.ellipse((95, y + 35, 225, y + 165), fill=c)
        d.text((265, y + 58), t, font=F(64), fill="#17342F"); d.text((710, y + 42), "+", font=F(82), fill="#E4572E")
    d.rounded_rectangle((60, 1480, 800, 1660), 90, fill="#1E8F5F" if n else "#E4572E")
    d.text((430, 1568), "Уже летит" if n else "Заказать", font=F(78), fill="white", anchor="mm")
    m.save(f"assets/screen{n}.png")
