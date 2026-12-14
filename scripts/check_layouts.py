"""只读检查 PPTX 相邻页面的构图。提示用于挑选缩略图，不替代放映检查。"""
import argparse
from math import ceil, floor

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def footprint(slide, width, height):
    """Project top-level objects onto a coarse grid, ignoring fonts, colors and small stickers."""
    cells = set()
    letters = 0
    for shape in slide.shapes:
        if None in (shape.left, shape.top, shape.width, shape.height):
            continue
        x, y = shape.left / width, shape.top / height
        w, h = shape.width / width, shape.height / height
        text = shape.text.strip() if shape.has_text_frame else ''
        if text:
            kind = 'text'
            letters += len(''.join(text.split()))
        elif shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
            if w * h < .055:
                continue
            kind = 'image'
        elif shape.has_table or shape.has_chart:
            kind = 'data'
        else:
            kind = 'other'
        for row in range(max(0, floor(9*y)), min(9, ceil(9*(y+h)))):
            for col in range(max(0, floor(12*x)), min(12, ceil(12*(x+w)))):
                cells.add((kind, row, col))
    return cells, letters


def similar(left, right):
    a, n = left
    b, m = right
    # A one-line question and a page of prose can have identical text boxes.
    if min(n, m) + 8 < .45 * (max(n, m) + 8):
        return False
    return bool(a and b) and len(a & b) >= .8 * len(a | b)


def repeated_runs(pages):
    start = 0
    for i in range(1, len(pages) + 1):
        if i == len(pages) or not similar(pages[i-1], pages[i]):
            if i - start >= 3:
                yield start + 1, i
            start = i


def inspect(path):
    deck = Presentation(path)
    return [footprint(s, deck.slide_width, deck.slide_height) for s in deck.slides]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx')
    pages = inspect(parser.parse_args().pptx)
    runs = list(repeated_runs(pages))
    print('各页顶层文本字数（不含表格、组合和图片内文字）', ' / '.join(str(n) for _, n in pages))
    for start, end in runs:
        print(f'第 {start}–{end} 页构图接近。若无需对照或连续演示，看看哪页值得换个讲法。')
    if not runs:
        print('未检出连续三页相近的对象分布。仍请并排看缩略图。')
