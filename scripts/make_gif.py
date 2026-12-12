"""把自己绘制的等大画帧做成可放进课件的循环 GIF。"""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image


def save_gif(frames, output, duration=150, colors=32):
    output = Path(output)
    if output.suffix.lower() != '.gif':
        raise ValueError('输出文件名应以 .gif 结尾。')
    if not 2 <= len(frames) <= 60:
        raise ValueError('请提供 2 至 60 帧。')
    width, height = frames[0].size
    if max(width, height) > 512 or any(f.size != (width, height) for f in frames):
        raise ValueError('各帧尺寸须一致，长边至多 512 像素。')
    if type(colors) is not int or not 2 <= colors <= 255:
        raise ValueError('调色板须为 2 至 255 色。')
    delays = [duration] * len(frames) if isinstance(duration, int) else list(duration)
    if len(delays) != len(frames) or any(type(d) is not int or not 40 <= d <= 10000 or d % 10 for d in delays):
        raise ValueError('每帧时长须为 40 至 10000 毫秒的整数，且为 10 的倍数。')

    # 全片共用调色板。保留第 255 号给透明背景，避免黑色轮廓丢失。
    sheet = Image.new('RGB', (width, height * len(frames)))
    masks = []
    for i, frame in enumerate(frames):
        frame = frame.convert('RGBA')
        mask = frame.getchannel('A').point(lambda a: 255 if a >= 128 else 0)
        masks.append(mask)
        sheet.paste(frame, (0, i * height), mask)
    indexed = sheet.quantize(colors=colors)
    indexed.putpalette(indexed.getpalette()[:colors * 3] + [0] * (768 - colors * 3))
    images = []
    for i, mask in enumerate(masks):
        tile = indexed.crop((0, i * height, width, (i + 1) * height))
        tile.paste(255, mask=mask.point(lambda a: 255 - a))
        images.append(tile)

    buffer = BytesIO()
    images[0].save(buffer, format='GIF', save_all=True, append_images=images[1:],
                   duration=delays, loop=0, disposal=2, transparency=255, background=255,
                   optimize=False)
    buffer.seek(0)
    with Image.open(buffer) as gif:
        first = gif.convert('RGBA').tobytes()
        for i in range(1, gif.n_frames):
            gif.seek(i)
            if gif.convert('RGBA').tobytes() != first:
                break
        else:
            raise ValueError('导出后画面没有变化，请调整动作或增加颜色。')
    with output.open('xb') as stream:
        stream.write(buffer.getvalue())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output')
    parser.add_argument('frames', nargs='+', help='按播放顺序列出画帧路径')
    parser.add_argument('--colors', type=int, default=32)
    parser.add_argument('--duration', type=int, default=150, help='每帧毫秒数')
    args = parser.parse_args()
    source = []
    for path in args.frames:
        with Image.open(path) as image:
            source.append(image.convert('RGBA'))
    save_gif(source, args.output, args.duration, args.colors)
