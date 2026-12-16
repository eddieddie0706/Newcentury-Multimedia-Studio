"""Render a small Chinese Dreamcore storyboard without network access."""
import argparse
import json
import re
import unicodedata
from itertools import count
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches as inch, Pt

rgb = RGBColor.from_string
RULES = {
    'school': {'fields': {'layout', 'clipart', 'on_click'}, 'image': 'optional'},
    'desktop': {'fields': set(), 'image': 'forbidden'},
    'dv': {'fields': {'stamp'}, 'image': 'required'},
}
STYLES = tuple(RULES)
ART = Path(__file__).resolve().parents[1] / 'assets' / 'clipart'
TRANSITIONS = {'blinds': {'dir':'horz'}, 'checker': {'dir':'across'},
               'wipe': {'dir':'r'}, 'split': {'orient':'vert', 'dir':'out'},
               'dissolve': {}, 'fade': {}, 'wheel': {'spokes':'4'}}
ENTRANCES = {'appear': ('1', None), 'wipe': ('22', 'wipe(right)'),
             'fade': ('10', 'fade'), 'blinds': ('3', 'blinds(horizontal)'),
             'box': ('4', 'box(out)'), 'checker': ('5', 'checkerboard(across)')}
PAGE_FIELDS = {'title', 'body', 'image', 'stamp', 'style', 'clipart', 'layout',
               'title_effect', 'title_gradient', 'on_click', 'transition', 'cover',
               'layers', 'background', 'angle', 'title_font', 'body_font'}
SCHOOL_IMAGES = {'classic': 'optional', 'scenery': 'required', 'plain': 'forbidden',
                 'reading': 'forbidden', 'closing': 'forbidden'}
FIELD_ERRORS = {'on_click': 'on_click 仅适用于校园课件。',
                'layout': 'layout 仅适用于校园课件。', 'clipart': 'clipart 仅适用于校园课件。',
                'stamp': '时间戳仅适用于 dv。'}


def panel(slide, x, y, w, h, color, edge=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, inch(x), inch(y), inch(w), inch(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    shape.shadow.inherit = False
    shape.line.fill.background()
    if edge:
        shape.line.color.rgb = rgb(edge)
        shape.line.width = Pt(1.5)
    return shape


FONT_NAMES = {
    '华文彩云': 'STCaiyun', '华文行楷': 'STXingkai', '华文新魏': 'STXinwei',
    '幼圆': 'YouYuan', '隶书': 'LiSu', '宋体': 'SimSun', '黑体': 'SimHei', '楷体': 'KaiTi',
}


def font_name(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('请为整段文字指定一个字体名。')
    return FONT_NAMES.get(value.strip(), value.strip())


def label(slide, value, x, y, w, h, size, font, color, center=False, bold=False, name='body', right=False, bubble=False):
    if not value:
        return
    font = font_name(font)
    lines = value.split('\n')
    units = max(sum(1 if unicodedata.east_asian_width(c) in 'WFA' else .72
                    for c in line) for line in lines)
    usable_w, usable_h = (w * .88, h * .86) if bubble else (w, h)
    size = min(size, int(usable_w * 68 / max(units, 1)), int(usable_h * 72 / (1.45 * len(lines))))
    if size < 16:
        raise ValueError('文字过长，请手动换行或拆页。')
    if bubble:
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGULAR_CALLOUT,
                                     inch(x), inch(y), inch(w), inch(h))
        box.adjustments[0], box.adjustments[1] = .35, .85
        box.fill.solid()
        box.fill.fore_color.rgb = rgb('FFFEC9')
        box.line.color.rgb = rgb('282013')
        box.line.width = Pt(1.3)
        box.shadow.inherit = False
    else:
        box = slide.shapes.add_textbox(inch(x), inch(y), inch(w), inch(h))
    box.name = name
    tf = box.text_frame
    tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, line in enumerate(lines):
        p = tf.add_paragraph() if i else tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
        if right:
            p.alignment = PP_ALIGN.RIGHT
        p.space_after = p.space_before = Pt(0)
        p.line_spacing = Pt(size * 1.36)
        run = p.add_run()
        run.text = line
        f = run.font
        f.name, f.size, f.bold = font, Pt(size), bold
        f.color.rgb = rgb(color)
        props = run._r.get_or_add_rPr()
        props.set('lang', 'zh-CN')
        ea = OxmlElement('a:ea')
        ea.set('typeface', font)
        props.append(ea)
    return box


def child(parent, tag, **attrs):
    node = OxmlElement(tag)
    node.attrib.update(attrs)
    parent.append(node)
    return node


def title_art(heading, page):
    if 'title_effect' in page:
        presets = {'wave': 'textWave1', 'arch': 'textArchUp'}
        effect = page['title_effect']
        if not isinstance(effect, str) or effect not in presets:
            raise ValueError('title_effect 仅支持 wave、arch。')
        warp = OxmlElement('a:prstTxWarp')
        warp.set('prst', presets[effect])
        heading.text_frame._txBody.bodyPr.insert(0, warp)
    if 'title_gradient' not in page:
        return
    colors = page['title_gradient']
    if not isinstance(colors, list) or len(colors) != 2 or not all(
            isinstance(c, str) and re.fullmatch('[0-9a-fA-F]{6}', c) for c in colors):
        raise ValueError('title_gradient 需要两个六位十六进制颜色。')
    for props in heading._element.xpath('.//a:rPr'):
        fill = OxmlElement('a:gradFill')
        stops = child(fill, 'a:gsLst')
        for pos, color in zip(('0', '100000'), colors):
            stop = child(stops, 'a:gs', pos=pos)
            child(stop, 'a:srgbClr', val=color.upper())
        child(fill, 'a:lin', ang='5400000')
        props.replace(props.find(qn('a:solidFill')), fill)


def photo(slide, path, w, h):
    with Image.open(path) as im:
        ratio = im.width / im.height
    pic = slide.shapes.add_picture(str(path), 0, 0, inch(w), inch(h))
    if ratio > w / h:
        pic.crop_left = pic.crop_right = (1 - w / h / ratio) / 2
    else:
        pic.crop_top = pic.crop_bottom = (1 - ratio * h / w) / 2


def school_clipart(slide, items, root):
    corners = {'tl': (0.1, 0.05), 'tr': (8.3, 0.05),
               'bl': (0.1, 6.5), 'br': (8.3, 6.5)}
    if not isinstance(items, dict):
        raise ValueError('clipart 只接受 tl、tr、bl、br 角标或自定义位置对象。')
    pictures = {}
    for slot, item in items.items():
        custom = isinstance(item, dict)
        if custom:
            if set(item) - {'width'} != {'src', 'x', 'y'}:
                raise ValueError('clipart 自定义位置需要 src、x、y，可选 width。')
            filename, x, y = item['src'], item['x'], item['y']
            if type(x) not in (int, float) or type(y) not in (int, float):
                raise ValueError('clipart 坐标须为数字。')
            if not (0 <= x <= 10 and 0 <= y <= 7.5):
                raise ValueError('clipart 坐标超出 4:3 画幅。')
        else:
            if slot not in corners:
                raise ValueError('clipart 只接受 tl、tr、bl、br 四个位置。')
            filename = item
        if not isinstance(filename, str):
            raise ValueError('剪贴画路径须为文本。')
        base = root
        if re.fullmatch('@[a-z]+', filename):
            base = ART
            filename = filename[1:] + '.gif'
            if not (base / filename).is_file():
                raise ValueError('找不到内置剪贴画 ' + filename)
        path = (base / filename).resolve()
        if not path.is_relative_to(base) or path.suffix.lower() not in ('.jpg', '.jpeg', '.gif', '.bmp', '.png'):
            raise ValueError('剪贴画须为输入目录内的 JPG、PNG、GIF 或 BMP。')
        with Image.open(path) as im:
            scale = min(1.6 / im.width, 0.95 / im.height)
            if custom and 'width' in item:
                width = item['width']
                if type(width) not in (int, float) or not 0 < width <= 10:
                    raise ValueError('clipart 的 width 须在 0 至 10 英寸之间。')
                scale = width / im.width
            w, h = im.width * scale, im.height * scale
        if custom:
            if x + w > 10 or y + h > 7.5:
                raise ValueError('clipart 坐标超出 4:3 画幅。')
        else:
            x, y = corners[slot]
            x += (1.6-w)/2
            y += (0.95-h)/2
        pic = slide.shapes.add_picture(str(path), inch(x), inch(y), inch(w), inch(h))
        pic.name = f'clipart-{slot}-{path.stem}'
        pictures[slot] = pic.shape_id
    return pictures


def classroom_layout(slide, page, layout, w):
    """Use editable text and the same fixed 4:3 margins as school_clipart."""
    title, body = page['title'], page.get('body', '')
    title_face = page.get('title_font', 'SimHei')
    strong = 'title_font' not in page
    if layout == 'closing':
        label(slide, title, .45, 1.35 if body else 2.55, w-.9, 2.1,
              68, title_face, 'FFFF00', True, strong, name='title')
        label(slide, body, .45, 3.85, w-.9, 2.1,
              60, page.get('body_font', 'SimHei'), 'FFFF00', True, 'body_font' not in page)
        return
    if layout == 'scenery':
        label(slide, title, .5, 1.1 if body else 2.5, w-1, 1.7,
              40, title_face, 'D00000', True, strong, name='title')
        label(slide, body, .7, 2.9, w-1.4, 3.5,
              28, page.get('body_font', 'KaiTi'), '000099', True, 'body_font' not in page)
        return
    label(slide, title, .55, 1.05, w-1.1, 1, 34, title_face, 'C00000', False, strong, name='title')
    # Keep the source string intact. Wrap CJK conservatively for the available width.
    lines = []
    for paragraph in body.split('\n'):
        while len(paragraph) > 26:
            cut = 26
            while cut > 1 and (paragraph[cut] in '，。；：？！、”）》」' or
                               paragraph[cut-1] in '（“《「'):
                cut -= 1
            lines.append(paragraph[:cut])
            paragraph = paragraph[cut:]
        lines.append(paragraph)
    label(slide, '\n'.join(lines), .55, 2.1, w-1.1, 4.3, 23,
          page.get('body_font', 'SimSun' if layout == 'reading' else 'SimHei'), '161616')


def click_sequence(slide, order, objects, *, free=False):
    if not isinstance(order, list):
        raise ValueError('on_click 仅支持数组。')
    if not order:
        return
    if free:
        targets = {'layer:' + key: [spid] for key, spid in objects.items()}
    else:
        targets = {'title': [], 'body': [], 'clipart': list(objects.values())}
        for slot, spid in objects.items():
            targets['clipart:' + slot] = [spid]
        for shape in slide.shapes:
            if shape.name in ('title', 'body'):
                targets[shape.name].append(shape.shape_id)

    ids = count(1)

    def time_node(parent, **attrs):
        return child(parent, 'p:cTn', id=str(next(ids)), **attrs)

    def timed_group(parent, delay, **attrs):
        node = time_node(child(parent, 'p:par'), fill='hold', **attrs)
        child(child(node, 'p:stCondLst'), 'p:cond', delay=delay)
        return child(node, 'p:childTnLst')

    timing = child(slide._element, 'p:timing')
    root = child(child(timing, 'p:tnLst'), 'p:par')
    timer = time_node(root, dur='indefinite', restart='never', nodeType='tmRoot')
    seq = child(child(timer, 'p:childTnLst'), 'p:seq', concurrent='1', nextAc='seek')
    main = time_node(seq, dur='indefinite', nodeType='mainSeq')
    steps = child(main, 'p:childTnLst')
    seen = set()
    for index, item in enumerate(order):
        spec = {'target': item} if isinstance(item, str) else item
        if not isinstance(spec, dict) or set(spec) - {'target', 'effect', 'duration', 'stagger'}:
            raise ValueError('on_click 仅支持目标名称或动画设置。')
        key = spec.get('target')
        if not isinstance(key, str) or key not in targets:
            if free:
                raise ValueError(f'on_click 找不到图层，请用 layer:名称 指定真实对象，收到 {key}。')
            raise ValueError('on_click 仅支持 title、body、clipart。可用 clipart:名称 指定单个剪贴画。')
        if not targets[key]:
            raise ValueError(f'on_click 找不到目标 {key}。')
        if seen.intersection(targets[key]):
            raise ValueError('on_click 不允许重复项。')
        seen.update(targets[key])
        effect = spec.get('effect', 'appear')
        if not isinstance(effect, str) or effect not in ENTRANCES:
            raise ValueError('未知入场效果。')
        duration = spec.get('duration', 600)
        stagger = spec.get('stagger', 0)
        if type(duration) is not int or not 1 <= duration <= 10000:
            raise ValueError('duration 需要 1 到 10000 毫秒的整数。')
        if type(stagger) is not int or not 0 <= stagger <= 5000:
            raise ValueError('stagger 需要 0 到 5000 毫秒的整数。')
        preset, filter_name = ENTRANCES[effect]
        step = timed_group(steps, 'indefinite')
        group = timed_group(step, '0')
        effects = timed_group(group, '0', presetID=preset, presetClass='entr',
                              presetSubtype='0', grpId=str(index), nodeType='clickEffect')
        for offset, spid in enumerate(targets[key]):
            container = timed_group(effects, str(offset * stagger)) if offset and stagger else effects
            action = child(container, 'p:set')
            behavior = child(action, 'p:cBhvr')
            time_node(behavior, dur='1', fill='hold')
            child(child(behavior, 'p:tgtEl'), 'p:spTgt', spid=str(spid))
            child(child(behavior, 'p:attrNameLst'), 'p:attrName').text = 'style.visibility'
            child(child(action, 'p:to'), 'p:strVal', val='visible')
            if filter_name:
                animation = child(container, 'p:animEffect', transition='in', filter=filter_name)
                behavior = child(animation, 'p:cBhvr')
                time_node(behavior, dur=str(duration), fill='hold')
                child(child(behavior, 'p:tgtEl'), 'p:spTgt', spid=str(spid))
    for tag, event in [('p:prevCondLst', 'onPrev'), ('p:nextCondLst', 'onNext')]:
        cond = child(child(seq, tag), 'p:cond', evt=event, delay='0')
        child(child(cond, 'p:tgtEl'), 'p:sldTgt')


def title_shadow(heading, color):
    for props in heading._element.xpath('.//a:rPr'):
        effects = OxmlElement('a:effectLst')
        shade = child(effects, 'a:outerShdw', blurRad='0', dist='30000', dir='2700000')
        child(shade, 'a:srgbClr', val=color)
        props.insert_element_before(effects, 'a:latin')


def color_hex(value):
    if not isinstance(value, str) or not re.fullmatch('[0-9a-fA-F]{6}', value):
        raise ValueError('颜色须为六位十六进制。')
    return value.upper()


TEXT_FIELDS = {'box', 'color', 'font', 'size', 'align', 'bold', 'bubble', 'role'}


def checked_box(spec):
    box = spec.get('box')
    if not isinstance(box, list) or len(box) != 4 or any(type(v) not in (int, float) for v in box):
        raise ValueError('box 需要 [左, 上, 宽, 高]。')
    x, y, width, height = box
    if not (x >= 0 and y >= 0 and width > 0 and height > 0 and x+width <= 10 and y+height <= 7.5):
        raise ValueError('对象超出 4:3 画幅。')
    return box


def placed_text(slide, spec, value, name, fonts, default_size=24):
    box = checked_box(spec)
    size = spec.get('size', default_size)
    if 'role' in spec:
        role = spec['role']
        if 'font' in spec or not isinstance(role, str) or role not in fonts:
            raise ValueError('role 需在顶层 fonts 中定义，且不能与 font 同用。')
        font = fonts[role]
    else:
        font = spec.get('font', 'SimSun')
    bubble = spec.get('bubble', False)
    if type(bubble) is not bool:
        raise ValueError('bubble 仅接受布尔值。')
    if bubble and box[1] + 1.35 * box[3] > 7.5:
        raise ValueError('请给提示气泡下方的尖角留出空间。')
    align = spec.get('align', 'center' if bubble else 'left')
    bold = spec.get('bold', False)
    if type(size) is not int or not 16 <= size <= 400:
        raise ValueError('需要有效字体及 16 至 400 的整数字号。')
    if align not in ('left', 'center', 'right') or type(bold) is not bool:
        raise ValueError('请检查 align 和 bold。')
    color = color_hex(spec.get('color'))
    return label(slide, value, *box, size, font, color, center=align == 'center',
                 bold=bold, name=name, right=align == 'right', bubble=bubble)


def cover_text(slide, page, name, fonts):
    spec = page['cover'].get(name)
    if not isinstance(spec, dict) or set(spec) - TEXT_FIELDS:
        raise ValueError(f'请检查 cover.{name} 的文字设置。')
    return placed_text(slide, spec, page[name], name, fonts, 54 if name == 'title' else 24)


def draw_cover(slide, page, fonts):
    cover = page['cover']
    if not isinstance(cover, dict) or set(cover) - {'background', 'angle', 'title', 'body', 'shadow'}:
        raise ValueError('请检查 cover 字段。')
    if ('background' in cover) == ('image' in page):
        raise ValueError('封面请在 cover.background 和页面 image 中选择一项。')
    paint_background(slide, cover)
    heading = cover_text(slide, page, 'title', fonts)
    title_art(heading, page)
    if 'shadow' in cover:
        title_shadow(heading, color_hex(cover['shadow']))
    if page.get('body'):
        cover_text(slide, page, 'body', fonts)
    elif 'body' in cover:
        raise ValueError('设置 cover.body 时请提供正文。')


def paint_background(slide, spec):
    colors = spec.get('background')
    bg = slide.background.fill
    if isinstance(colors, list):
        angle = spec.get('angle', 270)
        if len(colors) != 2 or type(angle) is not int or not 0 <= angle < 360:
            raise ValueError('渐变需要两种颜色，angle 为 0 至 359 的整数。')
        bg.gradient()
        bg.gradient_angle = angle
        for stop, color in zip(bg.gradient_stops, colors):
            stop.color.rgb = rgb(color_hex(color))
    elif 'angle' in spec:
        raise ValueError('angle 仅适用于渐变背景。')
    elif 'background' in spec:
        bg.solid()
        bg.fore_color.rgb = rgb(color_hex(colors))


SHAPES = {'rect': MSO_SHAPE.RECTANGLE, 'oval': MSO_SHAPE.OVAL,
          'arrow': MSO_SHAPE.RIGHT_ARROW, 'down': MSO_SHAPE.DOWN_ARROW,
          'star': MSO_SHAPE.STAR_5_POINT, 'burst': MSO_SHAPE.EXPLOSION1}


def free_layer(slide, key, spec, root, fonts):
    if not isinstance(spec, dict) or len(spec.keys() & {'src', 'text', 'shape'}) != 1:
        raise ValueError('每层从 src、text、shape 中选一种。')
    if 'src' in spec:
        shape_id = school_clipart(slide, {key: spec}, root)[key]
        slide.shapes[-1].name = key
        return shape_id
    if 'text' in spec:
        if spec.keys() - TEXT_FIELDS - {'text', 'shadow', 'title_effect', 'title_gradient'}:
            raise ValueError('请检查文字图层字段。')
        if not isinstance(spec['text'], str) or not spec['text'].strip():
            raise ValueError('文字图层需要非空文本。')
        obj = placed_text(slide, spec, spec['text'], key, fonts)
        title_art(obj, spec)
        if 'shadow' in spec:
            title_shadow(obj, color_hex(spec['shadow']))
    else:
        if spec.keys() - {'shape', 'box', 'fill', 'line', 'weight'} or spec['shape'] not in SHAPES:
            raise ValueError('请检查自选图形及字段。')
        if 'fill' not in spec and 'line' not in spec:
            raise ValueError('图形需要填充或描边。')
        weight = spec.get('weight', 2)
        if ('weight' in spec and 'line' not in spec) or type(weight) not in (int, float) or not 0 < weight <= 30:
            raise ValueError('weight 需要 line 且须大于 0、不超过 30 磅。')
        obj = slide.shapes.add_shape(SHAPES[spec['shape']], *map(inch, checked_box(spec)))
        obj.shadow.inherit = False
        obj.name = key
        if 'fill' in spec:
            obj.fill.solid()
            obj.fill.fore_color.rgb = rgb(color_hex(spec['fill']))
        else:
            obj.fill.background()
        if 'line' in spec:
            obj.line.color.rgb = rgb(color_hex(spec['line']))
            obj.line.width = Pt(weight)
        else:
            obj.line.fill.background()
    return obj.shape_id


def draw_free(slide, page, root, fonts):
    if page.keys() - {'layout', 'style', 'layers', 'background', 'angle', 'image', 'on_click', 'transition'}:
        raise ValueError('free 页请把文字、图形和独立图片都放进 layers。')
    layers = page.get('layers')
    if not isinstance(layers, dict) or not layers:
        raise ValueError('free 页需要非空的 layers 对象。')
    if 'image' in page and 'background' in page:
        raise ValueError('背景照片和底色只能选一项。')
    paint_background(slide, page)
    ids = {}
    for key, spec in layers.items():
        if not key.strip() or ':' in key:
            raise ValueError('图层名不能为空或含冒号。')
        try:
            ids[key] = free_layer(slide, key, spec, root, fonts)
        except (TypeError, ValueError, OSError) as exc:
            raise ValueError(f'图层 {key}，{exc}') from exc
    return ids


def draw(slide, page, style, w, root, fonts):
    if style not in STYLES:
        raise ValueError('未知风格 ' + str(style))
    rule = RULES[style]
    for field, error in FIELD_ERRORS.items():
        if field in page and field not in rule['fields']:
            raise ValueError(error)
    layout = page.get('layout', 'classic')
    free = layout == 'free'
    if not free:
        if page.keys() & {'layers', 'background', 'angle'}:
            raise ValueError('layers、background 和 angle 仅适用于 free 版式。')
        title = page['title']
        body = page.get('body', '')
        if not isinstance(title, str) or not title.strip() or not isinstance(body, str):
            raise ValueError('标题需为非空文本，正文需为文本。')
    image = rule['image']
    if style == 'school' and not free:
        if not isinstance(layout, str) or layout not in SCHOOL_IMAGES:
            raise ValueError('未知校园版式。')
        image = SCHOOL_IMAGES[layout]
    if page.keys() & {'title_font', 'body_font'}:
        if style != 'school' or 'cover' in page or free:
            raise ValueError('title_font 和 body_font 仅用于校园预设页。自排文字请在文字对象内写 font。')
        if 'body_font' in page and not body:
            raise ValueError('指定 body_font 时请提供正文。')
    if 'cover' in page and (style != 'school' or layout != 'classic'):
        raise ValueError('cover 仅适用于校园 classic 版式。')
    if ('title_effect' in page or 'title_gradient' in page) and (style != 'school' or layout != 'classic'):
        raise ValueError('title_effect 和 title_gradient 仅适用于校园 classic 版式。')
    if image == 'required' and not page.get('image'):
        raise ValueError('风景页需要 image。' if style == 'school' else 'dv 需要本地照片 image，不能用空白页代替。')
    if image == 'forbidden' and 'image' in page:
        raise ValueError('desktop 不接收图片。' if style == 'desktop' else '纯色版式不支持背景照片，请改用 scenery 或 classic。')
    if 'image' in page:
        path = (root / page['image']).resolve()
        if not path.is_relative_to(root) or path.suffix.lower() not in ('.jpg', '.jpeg', '.png'):
            raise ValueError('照片必须是输入文件所在目录或子目录中的 JPG / PNG。')
        photo(slide, path, w, 7.5)
    bg = slide.background.fill
    if style == 'school':
        if free:
            return draw_free(slide, page, root, fonts)
        pictures = school_clipart(slide, page.get('clipart', {}), root)
        if 'cover' in page:
            draw_cover(slide, page, fonts)
            return pictures
        if layout != 'classic':
            if layout != 'scenery':
                bg.solid()
                bg.fore_color.rgb = rgb({'plain':'FFFFFF', 'reading':'FFFAC6',
                                          'closing':'0000BB'}[layout])
            classroom_layout(slide, page, layout, w)
            return pictures
        bg.gradient()
        bg.gradient_angle = 270
        for stop, color in zip(bg.gradient_stops, ('76C9FF', 'F8FFFF')):
            stop.color.rgb = rgb(color)
        heading = label(slide, title, .45, 1.05 if body else 2.65, w-.9, 1.6,
                        48, page.get('title_font', 'SimHei'), '123788', True, 'title_font' not in page, name='title')
        title_art(heading, page)
        title_shadow(heading, 'FAFFFF')
        label(slide, body, .7, 2.85, w-1.4, 3.55, 29, page.get('body_font', 'KaiTi'), '133665', True)
        return pictures
    elif style == 'desktop':
        bg.solid()
        bg.fore_color.rgb = rgb('008080')
        panel(slide, .74, 1.26, w-1.48, 4.98, 'C0C0C0', 'FFFFFF')
        panel(slide, .81, 1.34, w-1.62, .57, '000080')
        label(slide, title, .96, 1.35, w-2.53, .55, 21, 'SimHei', 'FFFFFF', bold=True, name='title')
        panel(slide, w-1.31, 1.44, .36, .36, 'C0C0C0', 'FFFFFF')
        label(slide, '×', w-1.31, 1.44, .36, .36, 17, 'Arial', '000000', True, name='close')
        panel(slide, .91, 2.05, w-1.82, 3.99, 'FFFFFA', '717171')
        label(slide, body, 1.17, 2.22, w-2.34, 3.55, 24, 'SimSun', '181818')
    elif style == 'dv':
        if page.get('stamp'):
            panel(slide, .4, .38, 3.55, .52, '161918')
            label(slide, page['stamp'], .48, .39, 3.39, .5, 18, 'Courier New', 'FFAD58', name='stamp')
        panel(slide, 0, 5.62, w, 1.88, '111918')
        label(slide, title, .5, 5.69, w-1, .72, 26, 'SimSun', 'FFFFFF', True, name='title')
        label(slide, body, .5, 6.45, w-1, .91, 20, 'SimSun', 'F5F4DF', True)


def render(source, output, override=None):
    source, output = Path(source).resolve(), Path(output)
    data = json.loads(source.read_text(encoding='utf-8-sig'))
    if set(data) - {'slides', 'style', 'ratio', 'fonts'} or not isinstance(data.get('slides'), list) or not data['slides']:
        raise ValueError('检查顶层字段，slides 应为非空数组。')
    fonts = data.get('fonts', {})
    if not isinstance(fonts, dict) or any(not key.strip() for key in fonts):
        raise ValueError('fonts 应为文字用途和字体名的对应表。')
    fonts = {role: font_name(value) for role, value in fonts.items()}
    if output.suffix.lower() != '.pptx':
        raise ValueError('输出扩展名应为 .pptx')
    if data.get('ratio', '4:3') != '4:3':
        raise ValueError('画幅固定 4:3，宽屏内容请自行拆页重排。')
    w = 10
    deck = Presentation()
    deck.slide_width, deck.slide_height = inch(w), inch(7.5)
    for i, page in enumerate(data['slides'], 1):
        try:
            if not isinstance(page, dict) or set(page) - PAGE_FIELDS:
                raise ValueError('检查页面字段。')
            style = override or page.get('style', data.get('style', 'school'))
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            objects = draw(slide, page, style, w, source.parent, fonts)
            if 'transition' in page:
                transition = page['transition']
                if not isinstance(transition, str) or transition not in TRANSITIONS:
                    raise ValueError('未知页面切换效果。')
                node = child(slide._element, 'p:transition', spd='med', advClick='1')
                child(node, 'p:' + transition, **TRANSITIONS[transition])
            if 'on_click' in page:
                click_sequence(slide, page['on_click'], objects, free=page.get('layout') == 'free')
        except (KeyError, TypeError, ValueError, OSError) as exc:
            raise ValueError(f'第 {i} 页 {exc}') from exc
    with output.open('xb') as stream:
        deck.save(stream)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('output')
    parser.add_argument('--style', choices=STYLES)
    args = parser.parse_args()
    render(args.source, args.output, args.style)
