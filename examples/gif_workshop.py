"""同一朵小红花的三种画法，另附磁带机。用 python -m examples.gif_workshop 运行。"""
import argparse
from math import cos, pi, sin, tau
from pathlib import Path

from PIL import Image, ImageDraw

from scripts.make_gif import save_gif


def sparkle(draw, x, y, radius):
    for size, color in [(radius, '#ff9600'), (radius-2, '#ffff55'), (radius-4, 'white')]:
        if size > 0:
            draw.polygon([(x, y-size), (x+2, y-2), (x+size, y), (x+2, y+2),
                          (x, y+size), (x-2, y+2), (x-size, y), (x-2, y-2)], color)


def bloom(draw, x, y, size, angle, petals):
    for i in range(petals):
        a = angle + tau*i/petals
        cx, cy = x + size*cos(a), y + size*sin(a)
        for fraction, color in [(0.72, '#81001d'), (0.63, '#ff0033'), (0.45, '#ff3674'), (0.27, '#ff9cba')]:
            r = size*fraction
            offset = (0.72-fraction)*size*0.75
            draw.ellipse((cx-r-offset, cy-r-offset, cx+r-offset, cy+r-offset), color)
    r = size*0.77
    draw.ellipse((x-r, y-r, x+r, y+r), '#ffee00', '#bd4500')


def dancing(i):
    frame = Image.new('RGBA', (94, 90))
    d = ImageDraw.Draw(frame)
    lean = [0, 2, 4, 2, 0, -2, -4, -2][i]
    x, y = 47 + lean, 31 - abs(lean)
    for side in (-1, 1):
        foot = 79 - max(0, side*lean*2)
        d.line((47, 59, 47+side*10, foot), '#262054', 3)
        d.ellipse((47+side*13-9, foot-3, 47+side*13+9, foot+6), '#2634eb', 'navy')
        d.line((47+side*13-4, foot-1, 47+side*13, foot-1), 'white', 2)
        tip = 45 + side*lean*3
        d.polygon([(47, 64), (47+side*19, 52), (47+side*32, tip),
                   (47+side*24, tip+14), (47+side*9, 65)], '#15ce0c', '#006200')
    d.line((x, y, 47, 64), 'green', 4)
    bloom(d, x, y, 14, lean/18, 8)
    for eye in (x-4, x+4):
        d.line((eye, y-5, eye, y-4 if i == 4 else y-1), 'black', 2)
    d.arc((x-6, y-2, x+6, y+6), 10, 170, 'maroon', 2)
    return frame


def bouquet(i):
    frame = Image.new('RGBA', (142, 104))
    d = ImageDraw.Draw(frame)
    angle = tau*i/8
    for j in range(15):
        a = pi*j/14
        tip = (71+63*cos(a), 68-58*sin(a))
        d.polygon([(71, 88), (71+40*cos(a-.29), 64-30*sin(a)), tip,
                   (71+40*cos(a+.29), 64-30*sin(a))], '#00b509', '#005715')
        d.line((71, 85, *tip), '#baff12')
    for x, y, r in [(39, 44, 12), (72, 26, 13), (104, 42, 11), (58, 57, 10), (86, 55, 10)]:
        bloom(d, x, y, r, .2*sin(angle+x), 7)
    for side in [-1, 1]:
        d.polygon([(71, 81), (71+side*29, 96), (71+side*22, 96), (71+side*20, 102)],
                  '#db0014', '#830023')
        for j in range(10):
            color = ['#930018','#ef0020','#ff3760','#ffaaaa','#ffdeed'][min(j,9-j)]
            d.line((71, 78+j//2, 71+side*32, 69+2*j), color, 3)
    d.ellipse((63, 75, 79, 86), '#fb0020', '#600010')
    for j, (x, y) in enumerate([(17, 26), (117, 19), (101, 76), (37, 58)]):
        sparkle(d, x, y, round(7+6*cos(angle+j*pi/2)))
    return frame


def medal(i):
    frame = Image.new('RGBA', (150, 88))
    d = ImageDraw.Draw(frame)
    for j in range(4):
        points = []
        for k in range(48):
            a = tau*k/48
            r = (1 if k%2 else .79) - j*.05
            points.append((75+71*r*cos(a), 45+40*r*sin(a)))
        d.polygon(points, ['#8e001a','#ff1e00','#ffff00','#fb1473'][j])
    # 逐笔画出“真棒”，让没有中文字体的电脑也能显示。
    strokes = [
        [(1,2),(15,2)], [(8,0),(7,4)], [(3,13),(3,4),(13,4),(13,13)],
        [(3,6),(13,6)], [(3,8),(13,8)], [(3,10),(13,10)], [(0,13),(16,13)],
        [(6,13),(2,16)], [(10,13),(14,16)],
        [(20,4),(25,4)], [(23,0),(23,16)], [(23,4),(20,11)], [(23,6),(25,9)],
        [(26,2),(35,2)], [(26,4),(35,4)], [(25,6),(36,6)], [(30,0),(29,6),(25,10)],
        [(32,6),(36,10)], [(28,10),(34,10)], [(26,13),(36,13)], [(31,8),(31,16)]
    ]
    for offset, color, width in [(2,'#670061',5),(0,'#fff92c',3)]:
        for stroke in strokes:
            d.line([(38+2*x+offset, 28+2*y+offset) for x,y in stroke], color, width)
    bloom(d, 76, 13, 7, i*pi/32, 8)
    sparkle(d, 19+i*15, 65 if i%2 else 24, 10)
    return frame


def tape(i):
    frame = Image.new('RGBA', (134, 84))
    d = ImageDraw.Draw(frame)
    d.rounded_rectangle((3, 4, 130, 80), 5, '#202032', 'black', 2)
    d.rectangle((9, 10, 124, 60), '#fff1cb', '#858574')
    for j, color in enumerate(['#ec1732','#ff8400','#ffd800','#17ba72','#008ae2']):
        d.rectangle((10, 24+5*j, 123, 28+5*j), color)
    d.text((14, 10), 'A    STEREO   60', fill='navy')
    d.rounded_rectangle((24, 24, 110, 51), 12, '#24222e')
    d.rectangle((54, 31, 80, 43), '#9796a0')
    for x in (38, 96):
        d.ellipse((x-10, 27, x+10, 47), '#eee3ca')
        d.ellipse((x-6, 31, x+6, 43), '#191824')
        for j in range(6):
            a = tau*j/6 + i*tau/48
            d.line((x+4*cos(a),37+4*sin(a),x+8*cos(a),37+8*sin(a)), '#eee3ca', 2)
    d.polygon([(23,79),(31,63),(103,63),(111,79)], '#535262', 'black')
    for x in (35, 52, 82, 99):
        d.ellipse((x-3,69,x+3,75), 'black')
    return frame


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    for draw in (dancing, bouquet, medal, tape):
        save_gif([draw(i) for i in range(8)], args.directory / (draw.__name__ + '.gif'),
                 duration=160, colors=48)
