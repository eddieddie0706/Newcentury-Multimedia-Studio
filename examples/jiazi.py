"""重画会抬头的长尾夹。运行 python -m examples.jiazi out/jiazi.gif。"""
import sys
from math import cos, pi, sin
from PIL import Image, ImageDraw
from scripts.make_gif import save_gif

INK = '#0d1850'
S = 3


def frame(i):
    im = Image.new('RGBA', (192*S, 192*S))
    d = ImageDraw.Draw(im)

    def pts(pairs):
        return [(round(x*S), round(y*S)) for x, y in pairs]

    def oval(x, y, w, h, fill, outline=None, width=2):
        d.ellipse(pts([(x-w, y-h), (x+w, y+h)]), fill, outline, round(width*S))

    def path(points, color, width):
        d.line(pts(points), color, round(width*S), joint='curve')

    def shine(x, y, r):
        for scale, col in [(1.0, '#e18612'), (.78, '#ffed23'), (.49, 'white')]:
            d.polygon(pts([(x + r*scale*a, y + r*scale*b) for a, b in
                           [(0,-1), (.24,-.24), (.84,0), (.24,.24), (0,1),
                            (-.24,.24), (-.84,0), (-.24,-.24)]]), col)

    t = 2*pi*i/40
    look = min(1, max(0, (sin(t - .85)+.2)*2))
    bounce = 2*cos(t*2) - 5*look
    top = 77 + bounce
    for sign in (-1, 1):
        x = 96 + sign*39
        oval(x, 167, 25, 13, '#da6501', INK, 3)
        oval(x, 164, 22, 10, '#ffba00')
        oval(x-3, 161, 14, 5, '#fff372')
        oval(x-7, 159, 6, 2, 'white')
        # Each spring handle pivots about its hinge; the tips lag the bounce.
        wire = []
        for u, v in [(-16, 2), (-16, -7), (-9, -16), (-14, -34)] + [
            (14*cos(a*pi/24), -34 - 19*sin(a*pi/24)) for a in range(24, -1, -1)
        ] + [(9, -16), (16, -7), (16, 2)]:
            wire.append((96 + sign*(32+u-v*(.29+.11*sin(2*t-.4)+.13*look)), top+v))
        for dx, dy, width, col in [(0,0,11,INK), (0,0,7,'#7a86a3'),
                                   (-1,-1,4,'#c6eaff'), (-1.5,-1.5,1.6,'white')]:
            path([(x+dx, y+dy) for x, y in wire], col, width)

    # Enamel face, with a rolled lip at the top and a bevel along the base.
    base = 156 + bounce*.4
    points = [(40,top), (152,top), (172,base-9), (166,base), (26,base), (20,base-9)]
    d.polygon(pts(points), INK)
    for j in range(int((base-top-9)*S)):
        f = j/((base-top-9)*S)
        x = 43-19*f
        col = (int(12+23*f), int(193-141*f), int(255-50*f))
        path([(x,top+j/S), (192-x,top+j/S)], col, 1)
    path([(25,base-10),(29,base-5),(163,base-5),(167,base-10)], '#188eff', 4)
    path([(43,top+8),(26,base-12)], '#7ceeff', 3)
    d.rounded_rectangle(pts([(31,top-7),(161,top+8)]), 7*S, '#0b46b8', INK, 3*S)
    path([(38,top-3),(154,top-3)], '#7bfaff', 3)
    path([(41,top-3),(82,top-3)], 'white', 2)

    y = top + 34 - look*2
    for sign in (-1, 1):
        x = 96 + sign*24 - 4*look
        oval(x+sign*16, y+19, 10, 5, '#ff7b94')
        oval(x+sign*16-2, y+18, 5, 2, '#ffd2c6')
        eye = {6:.52, 7:0, 8:.6, 30:.4, 31:0, 32:.65}.get(i, 1)
        if eye:
            oval(x, y, 16, 19*eye, 'white', INK, 2.5)
            px, py = x-2-4*look, y+eye*(1-6*look)
            oval(px, py, 9, 12*eye, '#082055')
            oval(px-2, py-4*eye, 4, 4*eye, 'white')
            oval(px+3, py+5*eye, 2, 2*eye, '#4ee9ff')
        else:
            path([(x-13,y+3), (x-6,y), (x+3,y-1), (x+13,y+3)], INK, 4)
    mid = 96-5*look
    oval(mid, y+21, 12, 9+look*2, INK)
    oval(mid, y+24, 8, 4+look*2, '#ff727d')
    path([(mid-10, y+13),(mid+10, y+13)], '#0c81ec', 5)
    if look:
        shine(19, 36, look*(13+4*sin(5*t)))
        shine(29, 18, look*6)
    shine(154, top-1, 7+4*cos(3*t))
    return im.resize((192, 192), Image.Resampling.LANCZOS)


if __name__ == '__main__':
    save_gif([frame(i) for i in range(40)], sys.argv[1], duration=100, colors=128)
