"""一次性画稿：为《认识 TRAE》画两枚专属动图。"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.make_gif import save_gif

HERE = Path(__file__).resolve().parent
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
MONO_B = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def font(path, size):
    return ImageFont.truetype(path, size)


def star(d, x, y, r, color):
    d.polygon([(x, y-r), (x+r*.28, y-r*.28), (x+r, y), (x+r*.28, y+r*.28),
               (x, y+r), (x-r*.28, y+r*.28), (x-r, y), (x-r*.28, y-r*.28)], color)


def cursor(d, x, y, scale=1.0):
    """Windows 98 风格的白箭头光标。"""
    pts = [(0, 0), (0, 14), (3.5, 10.5), (6.5, 16), (9, 14.8), (6, 9.5), (11, 9.5)]
    pts = [(x + px*scale, y + py*scale) for px, py in pts]
    d.polygon(pts, 'white', 'black')
    d.line(pts + [pts[0]], 'black', 1)


def crt_frame(step):
    frame = Image.new('RGBA', (260, 220))
    d = ImageDraw.Draw(frame)

    # 显示器外壳与底座
    d.rounded_rectangle((18, 10, 242, 170), 12, '#d6cfb8', '#2f2a26', 3)
    d.rounded_rectangle((30, 22, 230, 156), 7, '#3a3a36', '#1d1b18', 2)
    d.polygon([(100, 170), (160, 170), (176, 198), (84, 198)], '#d6cfb8', '#2f2a26')
    d.rectangle((70, 198, 190, 208), '#c9c2ab', '#2f2a26')
    d.ellipse((223, 176, 231, 184), '#38ff56', '#145c1c')

    # 屏幕
    d.rectangle((40, 32, 238, 144), '#07160f', '#111111')
    d.rectangle((40, 32, 238, 45), '#000080')
    d.text((45, 34), 'TRAE - src/app.ts', font=font(MONO, 9), fill='white')
    d.rectangle((230, 34, 236, 40), '#c0c0c0', '#ffffff')
    for y in range(48, 143, 4):
        d.line((41, y, 237, y), '#0d2318')

    lines = [
        ('function hello() {', '#7dffa0'),
        ("  return 'TRAE';", '#7dffa0'),
        ('}', '#7dffa0'),
        ('> test', '#ffe45c'),
        ('OK  build done', '#ffe45c'),
    ]
    shown = [0, 1, 1, 2, 2, 3, 4, 5, 5, 5, 0, 0, 0, 0][step]
    for i in range(shown):
        d.text((48, 52 + i*12), lines[i][0], font=font(MONO, 9), fill=lines[i][1])

    # 光标闪烁
    if step in (0, 1, 3, 5, 6, 9, 11):
        cy = 52 + shown*12 if shown else 52
        d.rectangle((48, cy, 56, cy + 8), '#7dffa0')

    # 屏幕右上角的小闪光，只在最后两帧亮
    if step in (7, 8):
        star(d, 226, 24, 8 if step == 8 else 5, '#ffe45c')
        star(d, 226, 24, 3, 'white')
    return frame


def click_frame(step):
    frame = Image.new('RGBA', (240, 180))
    d = ImageDraw.Draw(frame)

    # 一小块青绿桌面
    d.rounded_rectangle((8, 8, 232, 172), 4, '#008080', '#004848', 2)

    # 桌面上的 TRAE 图标
    d.rectangle((36, 42, 70, 70), '#d6cfb8', '#222222', 2)
    d.rectangle((40, 46, 66, 65), '#000080', '#222222')
    d.rectangle((50, 70, 56, 74), '#d6cfb8', '#222222')
    d.rectangle((29, 77, 79, 90), '#000080')
    d.text((32, 79), 'TRAE', font=font(SANS_B, 10), fill='white')

    path = [(205, 150), (180, 135), (150, 115), (115, 95), (85, 80),
            (65, 68), (60, 64), (60, 64), (60, 64), (60, 64),
            (60, 64), (60, 64), (90, 84), (135, 110), (170, 130), (205, 150)]
    cx, cy = path[step]

    # 双击时的黄色闪光
    if step in (5, 6, 7, 8):
        star(d, 54, 42, (7, 10, 12, 8)[step-5], '#ffe45c')
        star(d, 54, 42, 3, 'white')

    # 点开后的小窗口
    if 7 <= step <= 11:
        d.rectangle((100, 30, 228, 130), '#c0c0c0', '#222222', 2)
        d.rectangle((100, 30, 228, 44), '#000080')
        d.text((104, 32), 'TRAE', font=font(SANS_B, 9), fill='white')
        d.rectangle((220, 32, 226, 38), '#c0c0c0', '#ffffff')
        d.rectangle((106, 48, 222, 122), '#07160f', '#222222')
        code = ['function hello() {', "  return 'TRAE';", '}', '> npm test']
        for i, line in enumerate(code):
            d.text((110, 53 + i*13), line, font=font(MONO, 8),
                   fill='#7dffa0' if i < 3 else '#ffe45c')
        d.rectangle((110, 111, 118, 118), '#7dffa0')

    cursor(d, cx, cy)
    return frame


if __name__ == '__main__':
    HERE.mkdir(parents=True, exist_ok=True)
    save_gif([crt_frame(i) for i in range(14)], HERE / 'crt-typing.gif',
             duration=[140, 160, 160, 160, 160, 180, 200, 240, 420, 280, 160, 160, 160, 160],
             colors=64)
    save_gif([click_frame(i) for i in range(16)], HERE / 'double-click.gif',
             duration=[200, 140, 140, 140, 140, 120, 120, 180, 300, 300, 300, 240, 160, 140, 140, 200],
             colors=64)
    print('done')
