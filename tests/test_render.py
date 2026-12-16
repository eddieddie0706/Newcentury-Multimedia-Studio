import json
import uuid
import unittest
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from scripts.render import render

ROOT = Path(__file__).resolve().parents[1]


class Smoke(unittest.TestCase):
    def setUp(self):
        self.root = ROOT / 'out' / uuid.uuid4().hex
        self.root.mkdir(parents=True)
        self.addCleanup(self.clean_files)
        self.src = self.root / 'source.json'
        self.out = self.root / 'out.pptx'

    def clean_files(self):
        for file in self.root.iterdir():
            file.unlink()
        self.root.rmdir()

    def write(self, page, ratio='4:3'):
        self.src.write_text(json.dumps({'ratio':ratio, 'slides':[page]}), encoding='utf-8')

    def test_example(self):
        src = ROOT / 'examples/summer.json'
        spec = json.loads(src.read_text(encoding='utf-8'))
        for style in ('school', 'desktop'):
            out = self.root / (style + '.pptx')
            render(src, out, style)
            deck = Presentation(out)
            self.assertEqual(deck.slide_width * 3, deck.slide_height * 4)
            self.assertEqual(len(deck.slides), len(spec['slides']))
            for slide, item in zip(deck.slides, spec['slides']):
                texts = [s.text for s in slide.shapes if s.has_text_frame]
                for key in ('title', 'body'):
                    self.assertIn(item[key], texts)
                for s in slide.shapes:
                    self.assertGreaterEqual(min(s.left, s.top), 0)
                    self.assertLessEqual(s.left + s.width, deck.slide_width + 2)
                    self.assertLessEqual(s.top + s.height, deck.slide_height + 2)
            with self.assertRaises(FileExistsError):
                render(src, out, style)

    def test_ratio_rejects_widescreen(self):
        for ratio in ('16:9', None, 43, ''):
            self.write({'title':'测试'}, ratio)
            with self.assertRaisesRegex(ValueError, '4:3'):
                render(self.src, self.out)
            self.assertFalse(self.out.exists())
        for style in ('school', 'desktop', 'dv'):
            with self.subTest(style=style):
                page = {'style':style, 'title':'测试'}
                if style == 'dv':
                    Image.new('RGB', (160, 90), 'gray').save(self.root / 'wide.jpg')
                    page['image'] = 'wide.jpg'
                self.write(page)
                out = self.root / (style + '.pptx')
                render(self.src, out)
                deck = Presentation(out)
                self.assertEqual((deck.slide_width, deck.slide_height), (9144000, 6858000))
                if style == 'dv':
                    pic = deck.slides[0].shapes[0]
                    self.assertAlmostEqual(pic.crop_left, 0.125)
                    self.assertAlmostEqual(pic.crop_right, 0.125)

    def test_photo(self):
        Image.new('RGB', (100, 80), 'gray').save(self.root / 'test.jpg')
        for style in ('school', 'dv'):
            self.write({'style':style, 'title':'测试', 'image':'test.jpg', 'body':'日期 2026-12-09'})
            out = self.root / (style + '.pptx')
            render(self.src, out)
            deck = Presentation(out)
            self.assertEqual(deck.slide_width * 3, deck.slide_height * 4)
            pic = deck.slides[0].shapes[0]
            self.assertEqual(pic.shape_type, MSO_SHAPE_TYPE.PICTURE)
            self.assertGreater(pic.crop_top, 0)

    def test_school_independent_clipart(self):
        items = {'tl':'sun.gif', 'tr':'butterfly.gif', 'bl':'pupil.bmp', 'br':'book.png'}
        for name in items.values():
            im = Image.new('RGB', (40, 20), 'red')
            if name.endswith('.gif'):
                im.save(self.root / name, save_all=True, duration=180, loop=0,
                        append_images=[Image.new('RGB', im.size, 'blue')])
            else:
                im.save(self.root / name)
        self.write({'title':'公开课', 'clipart':items})
        render(self.src, self.out)
        deck = Presentation(self.out)
        pics = [s for s in deck.slides[0].shapes if s.shape_type == MSO_SHAPE_TYPE.PICTURE]
        self.assertEqual(len(pics), 4)
        for pic, (corner, filename) in zip(pics, items.items()):
            self.assertTrue(pic.name.startswith('clipart-' + corner))
            self.assertEqual(pic.image.blob, (self.root / filename).read_bytes())
            self.assertEqual(pic.width, 2 * pic.height)
            self.assertLessEqual(pic.left + pic.width, deck.slide_width)
            self.assertLessEqual(pic.top + pic.height, deck.slide_height)

    def test_classroom_sequence(self):
        render(ROOT / 'examples/classroom.json', self.out)
        deck = Presentation(self.out)
        self.assertEqual(len(deck.slides), 6)
        self.assertEqual(str(deck.slides[2].background.fill.fore_color.rgb), 'FFFAC6')
        self.assertEqual(str(deck.slides[4].background.fill.fore_color.rgb), '0000BB')
        self.assertEqual(deck.slides[5].shapes[0].text, '课后练笔')

    def test_scenery_requires_photo(self):
        self.write({'layout':'scenery', 'title':'想一想'})
        with self.assertRaisesRegex(ValueError, 'image'):
            render(self.src, self.out)
        Image.new('RGB', (160, 90), 'white').save(self.root / 'lake.jpg')
        self.write({'layout':'scenery', 'title':'想一想', 'image':'lake.jpg'})
        render(self.src, self.out)
        self.assertEqual(Presentation(self.out).slides[0].shapes[1].text, '想一想')

    def test_missing_image(self):
        self.write({'style':'dv','title':'测试'})
        with self.assertRaisesRegex(ValueError,'照片'):
            render(self.src, self.out)
        self.assertFalse(self.out.exists())

    def test_long_text(self):
        self.write({'title':'测试', 'body':'长文本'*100})
        with self.assertRaisesRegex(ValueError,'拆页'):
            render(self.src, self.out)

    def test_unknown_field(self):
        self.write({'title':'测试','notes':'不可遗漏'})
        with self.assertRaisesRegex(ValueError,'字段'):
            render(self.src, self.out)

    def test_title_art(self):
        pages = [{'title':'波浪', 'title_effect':'wave', 'title_gradient':['FFD800','ff8a00']},
                 {'title':'上弧', 'title_effect':'arch'},
                 {'title':'渐变', 'title_gradient':['FF0000','0000FF']}]
        self.src.write_text(json.dumps({'slides':pages}), encoding='utf-8')
        render(self.src, self.out)
        slides = Presentation(self.out).slides
        for i, preset in enumerate(('textWave1', 'textArchUp')):
            xml = slides[i]._element
            self.assertTrue(xml.xpath(f'.//a:bodyPr/*[1][self::a:prstTxWarp][@prst="{preset}"]'))
        xml = slides[0]._element
        self.assertEqual(xml.xpath('.//a:rPr/a:gradFill//a:srgbClr/@val'), ['FFD800', 'FF8A00'])
        self.assertEqual(xml.xpath('.//a:rPr/a:gradFill//a:gs/@pos'), ['0', '100000'])
        self.assertFalse(xml.xpath('.//a:rPr/a:solidFill'))
        self.assertTrue(xml.xpath('.//a:outerShdw'))
        self.assertTrue(slides[2]._element.xpath('.//a:rPr/a:gradFill'))
        self.assertFalse(slides[2]._element.xpath('.//a:prstTxWarp'))

    def test_invalid_title_art(self):
        for fields, error in [({'title_effect':'bad'}, '仅支持 wave、arch'),
                              ({'title_gradient':['123456','12345Z']}, 'title_gradient'),
                              ({'title_gradient':None}, 'title_gradient'),
                              ({'layout':'plain','title_effect':'wave'}, 'classic'),
                              ({'style':'desktop','title_gradient':['123456','abcdef']}, 'classic')]:
            self.write({'title':'标题', **fields})
            with self.assertRaisesRegex(ValueError, error):
                render(self.src, self.out)

    def test_click_order(self):
        Image.new('RGB', (20, 10)).save(self.root / 'sun.png')
        self.write({'title':'问题', 'body':'答案', 'layout':'reading',
                    'clipart':{'tr':'sun.png', 'bl':'sun.png'},
                    'on_click':['body', 'clipart', 'title']})
        render(self.src, self.out)
        slide = Presentation(self.out).slides[0]
        ids = {shape.name:str(shape.shape_id) for shape in slide.shapes}
        groups = slide._element.xpath('./p:timing//p:cTn[@nodeType="clickEffect"]')
        self.assertEqual([g.xpath('.//p:spTgt/@spid', namespaces=g.nsmap) for g in groups],
                         [[ids['body']], [ids['clipart-tr-sun'], ids['clipart-bl-sun']], [ids['title']]])
        nodes = slide._element.xpath('.//p:cTn/@id')
        self.assertEqual(len(nodes), len(set(nodes)))
        self.assertTrue(slide._element.xpath('.//p:nextCondLst/p:cond[@evt="onNext"]'))

    def test_no_click_by_default(self):
        render(ROOT / 'examples/classroom.json', self.out)
        for slide in Presentation(self.out).slides:
            self.assertFalse(slide._element.xpath('./p:timing'))

    def test_invalid_click(self):
        for order, error in [(['answer'], '仅支持'), ('body', '仅支持'),
                             (['title','title'], '重复'), (['body'], '找不到'),
                             (['clipart'], '找不到')]:
            self.write({'title':'提问', 'on_click':order})
            with self.assertRaisesRegex(ValueError, error):
                render(self.src, self.out)
        self.write({'style':'desktop','title':'提问','on_click':['title']})
        with self.assertRaisesRegex(ValueError, '校园'):
            render(self.src, self.out)

    def test_positioned_clipart(self):
        Image.new('RGB', (80, 40)).save(self.root / 'sun.png')
        self.write({'title':'太阳', 'clipart':{'pos1':{'src':'sun.png','x':5.2,'y':0.4},
                                               'tr':'sun.png'}, 'on_click':['clipart']})
        render(self.src, self.out)
        slide = Presentation(self.out).slides[0]
        pic = slide.shapes[0]
        self.assertEqual((pic.left, pic.top), (4754880, 365760))
        self.assertEqual(pic.name, 'clipart-pos1-sun')
        self.assertEqual(slide._element.xpath('.//p:spTgt/@spid'),
                         [str(slide.shapes[i].shape_id) for i in (0, 1)])

    def test_invalid_position(self):
        Image.new('RGB', (80, 40)).save(self.root / 'sun.png')
        pos = {'src':'sun.png', 'x':0, 'y':0}
        for field in pos:
            self.write({'title':'太阳', 'clipart':{'a':{k:v for k,v in pos.items() if k != field}}})
            with self.assertRaisesRegex(ValueError, 'src、x、y'):
                render(self.src, self.out)
        for changes, error in [({'x':9}, '超出'), ({'y':7}, '超出'), ({'x':-1}, '超出'),
                               ({'y':False}, '数字'), ({'src':'../sun.png'}, '输入目录')]:
            self.write({'title':'太阳', 'clipart':{'a':{**pos, **changes}}})
            with self.assertRaisesRegex(ValueError, error):
                render(self.src, self.out)

    def test_motion_lesson(self):
        render(ROOT / 'examples/motion.json', self.out)
        deck = Presentation(self.out)
        self.assertEqual(len(deck.slides), 5)
        for slide, transition in zip(list(deck.slides)[1:], ('blinds', 'checker', 'split', 'dissolve')):
            xml = slide._element
            self.assertTrue(xml.xpath(f'./p:transition/p:{transition}'))
            self.assertTrue(xml.xpath('./p:transition/following-sibling::p:timing'))
        slide = deck.slides[2]
        xml = slide._element
        self.assertEqual(len(xml.xpath('.//p:cTn[@nodeType="clickEffect"]')), 1)
        self.assertEqual(xml.xpath('.//p:animEffect/@filter'), ['blinds(horizontal)'] * 3)
        self.assertEqual(xml.xpath('.//p:animEffect//p:cTn/@dur'), ['550'] * 3)
        delays = xml.xpath('.//p:stCondLst/p:cond/@delay')
        self.assertEqual(delays[-2:], ['750', '1500'])
        targets = {str(shape.shape_id):shape.left for shape in slide.shapes}
        positions = [targets[key] for key in xml.xpath('.//p:animEffect//p:spTgt/@spid')]
        self.assertLess(positions[1], positions[0])
        self.assertGreater(positions[2], positions[0])
        first = deck.slides[0]
        pc = next(s for s in first.shapes if s.name == 'clipart-pc-computer')
        self.assertEqual(first._element.xpath('.//p:animEffect//p:spTgt/@spid'), [str(pc.shape_id)])
        self.assertEqual(pc.image.blob, (ROOT / 'assets/clipart/computer.gif').read_bytes())

    def test_builtin_animation_frames(self):
        for name in ('book', 'computer', 'flowers', 'sun', 'stars', 'butterfly', 'arrow'):
            with Image.open(ROOT / 'assets/clipart' / (name + '.gif')) as image:
                self.assertEqual(image.info['loop'], 0)
                frames = set()
                for index in range(image.n_frames):
                    image.seek(index)
                    frames.add(image.convert('RGBA').tobytes())
                self.assertGreater(len(frames), 1, name)

    def test_invalid_motion(self):
        for settings, error in [({'transition':'bad'}, '切换'),
                                ({'clipart':{'tr':'@missing'}}, '内置'),
                                ({'clipart':{'tr':'../bad.gif'}}, '输入目录'),
                                ({'on_click':[{'target':'title','effect':'bad'}]}, '入场'),
                                ({'on_click':[{'target':'title','stagger':-1}]}, 'stagger'),
                                ({'on_click':[{'target':'title','duration':False}]}, 'duration'),
                                ({'clipart':{'tr':'@sun'},'on_click':['clipart:tr','clipart']}, '重复')]:
            self.write({'title':'测试', **settings})
            with self.assertRaisesRegex(ValueError, error):
                render(self.src, self.out)

    def test_new_gif_in_deck(self):
        from scripts.make_gif import save_gif
        from PIL import ImageDraw

        frames = []
        for x in [1, 7, 13]:
            frame = Image.new('RGBA', (24, 16))
            draw = ImageDraw.Draw(frame)
            draw.rectangle((x, 3, x+4, 12), 'red', 'black')
            frames.append(frame)
        output = self.root / 'pencil.gif'
        save_gif(frames, output, [110, 140, 350], colors=4)
        with Image.open(output) as gif:
            self.assertEqual(gif.info['loop'], 0)
            self.assertEqual(gif.n_frames, 3)
            for i, duration in enumerate([110, 140, 350]):
                gif.seek(i)
                self.assertEqual(gif.info['duration'], duration)
                self.assertEqual(gif.convert('RGBA').tobytes(), frames[i].tobytes())
        self.write({'title':'画一画', 'clipart':{'br':'pencil.gif'}})
        render(self.src, self.out)
        slide = Presentation(self.out).slides[0]
        self.assertEqual(slide.shapes[0].image.blob, output.read_bytes())
        with self.assertRaises(FileExistsError):
            save_gif(frames, output)

    def test_invalid_gif_frames(self):
        from scripts.make_gif import save_gif

        output = self.root / 'test.gif'
        frame = Image.new('RGBA', (40, 20), 'red')
        for frames, error in [([frame], '帧'), ([frame, frame], '变化'),
                              ([frame, Image.new('RGBA', (20, 20))], '尺寸')]:
            with self.assertRaisesRegex(ValueError, error):
                save_gif(frames, output)
        with self.assertRaisesRegex(ValueError, '时长'):
            save_gif([frame, frame], output, duration=[120])
        self.assertFalse(output.exists())

    def test_workshop_loops(self):
        from examples import gif_workshop
        from scripts.make_gif import save_gif

        for draw in (gif_workshop.dancing, gif_workshop.bouquet, gif_workshop.medal, gif_workshop.tape):
            frames = [draw(i) for i in range(8)]
            output = self.root / (draw.__name__ + '.gif')
            save_gif(frames, output, 160, 48)
            with Image.open(output) as gif:
                self.assertEqual(gif.n_frames, 8)
                self.assertEqual(gif.info['loop'], 0)
                for i, original in enumerate(frames):
                    gif.seek(i)
                    alpha = gif.convert('RGBA').getchannel('A')
                    self.assertEqual(alpha.tobytes(), original.getchannel('A').tobytes())

    def test_lettering_lesson(self):
        render(ROOT / 'examples/lettering.json', self.out)
        cover, demo, card = Presentation(self.out).slides
        for slide, name, font in [(cover, '题目', 'STCaiyun'), (cover, '任务', 'STXinwei'),
                                  (demo, '提问', 'STXinwei'), (demo, '提示', 'YouYuan'),
                                  (card, '名字', 'STXingkai'), (card, '年级', 'LiSu'),
                                  (card, '校名', 'LiSu'), (card, '爱好', 'SimSun')]:
            shape = next(s for s in slide.shapes if s.name == name)
            for paragraph in shape.text_frame.paragraphs:
                self.assertEqual(len(paragraph.runs), 1)
                self.assertEqual(paragraph.runs[0].font.name, font)
            self.assertEqual(set(shape._element.xpath('.//a:ea/@typeface')), {font})
        mascot, hint = list(demo.shapes)[-2:]
        self.assertEqual(mascot.image.blob, (ROOT / 'assets/clipart/jiazi.gif').read_bytes())
        self.assertIn('先选中名字', hint.text)
        self.assertEqual(hint._element.xpath('.//a:prstGeom/@prst'), ['wedgeRoundRectCallout'])
        self.assertEqual(set(demo._element.xpath('.//p:spTgt/@spid')), {str(hint.shape_id)})

    def test_named_fonts_and_presets(self):
        data = {'fonts': {'课题': '华文彩云'}, 'slides': [
            {'title': '春晓', 'cover': {'background': 'FFFFFF', 'title': {
                'box': [1, 1, 6, 2], 'role': '课题', 'color': '000000'}}},
            {'title': '春晓', 'title_font': '华文行楷', 'body': '孟浩然', 'body_font': '隶书'},
            {'layout': 'reading', 'title': '春晓', 'title_font': '华文新魏',
             'body': '春眠不觉晓', 'body_font': '宋体'}]}
        self.src.write_text(json.dumps(data), encoding='utf-8')
        render(self.src, self.out)
        faces = [s.text_frame.paragraphs[0].runs[0].font.name
                 for slide in Presentation(self.out).slides for s in slide.shapes]
        self.assertEqual(faces, ['STCaiyun', 'STXingkai', 'LiSu', 'STXinwei', 'SimSun'])

    def test_bad_typography(self):
        text = {'text': '林小雨', 'box': [1, 1, 6, 2], 'color': '000000'}
        for changes in [{'role': '未知'}, {'role': '题签', 'font': '宋体'}, {'font': ' '},
                        {'font': ['宋体', '幼圆']}, {'bubble': 1},
                        {'bubble': True, 'box': [1, 5.5, 6, 2]}]:
            data = {'fonts': {'题签': '隶书'}, 'slides': [
                {'layout': 'free', 'layers': {'名字': {**text, **changes}}}]}
            self.src.write_text(json.dumps(data), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, '第 1 页 图层 名字'):
                render(self.src, self.out)
        for fields in [{'title_font': ''}, {'body_font': '幼圆'},
                       {'style': 'desktop', 'title_font': '华文彩云'}]:
            self.write({'title': '试一试', **fields})
            with self.assertRaises(ValueError):
                render(self.src, self.out)

    def test_offline_clipart_catalog(self):
        folder = ROOT / 'assets' / 'clipart'
        files = sorted(folder.glob('*.gif'))
        catalog = (folder / 'README.md').read_text(encoding='utf-8')
        guide = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        pages = []
        for path in files:
            alias = '@' + path.stem
            self.assertIn(f'`{alias}`', catalog)
            self.assertIn(f'`{alias}`', guide)
            self.assertIn(f'({path.name})', catalog)
            pages.append({'title':path.stem, 'clipart':{'tr':alias}})
        self.src.write_text(json.dumps({'slides':pages}), encoding='utf-8')
        render(self.src, self.out)
        deck = Presentation(self.out)
        self.assertEqual(len(deck.slides), len(files))
        for slide, path in zip(deck.slides, files):
            with self.subTest(name=path.name):
                self.assertEqual(slide.shapes[0].image.blob, path.read_bytes())
                with Image.open(path) as gif:
                    self.assertEqual(gif.info['loop'], 0)
                    frames = set()
                    for index in range(gif.n_frames):
                        gif.seek(index)
                        image = gif.convert('RGBA')
                        self.assertEqual(image.getchannel('A').getextrema(), (0, 255))
                        frames.add(image.tobytes())
                    self.assertGreater(len(frames), 1)

    def test_free_cover(self):
        title = {'box':[1, .5, 7, 3], 'color':'ffe189', 'align':'right',
                 'size':48, 'font':'KaiTi', 'bold':True}
        cover = {'background':'430d35', 'title':title, 'shadow':'971040',
                 'body':{'box':[.8, 6, 5, .8], 'color':'FFFFFF'}}
        self.write({'title':'听，\n谁在唱歌？', 'body':'音乐', 'cover':cover,
                    'clipart':{'notes':{'src':'@music', 'x':5, 'y':3.5, 'width':3.5}},
                    'on_click':['title']})
        render(self.src, self.out)
        slide = Presentation(self.out).slides[0]
        pic, heading, caption = slide.shapes
        self.assertEqual(str(slide.background.fill.fore_color.rgb), '430D35')
        self.assertEqual((pic.width, pic.height), (3200400, 2286000))
        self.assertEqual((heading.left, heading.top, heading.width), (914400, 457200, 6400800))
        self.assertEqual(heading._element.xpath('.//a:pPr/@algn'), ['r','r'])
        self.assertEqual(heading._element.xpath('.//a:outerShdw/a:srgbClr/@val'), ['971040']*2)
        self.assertEqual(heading._element.xpath('.//a:ea/@typeface'), ['KaiTi']*2)
        self.assertEqual(heading._element.xpath('.//a:solidFill/a:srgbClr/@val'), ['FFE189']*2)
        self.assertEqual(caption.text, '音乐')
        self.assertEqual(slide._element.xpath('.//p:spTgt/@spid'), [str(heading.shape_id)])

    def test_cover_backgrounds(self):
        Image.new('RGB', (40, 30), 'red').save(self.root / 'scene.png')
        title = {'box':[.5, 1, 8, 2], 'color':'004A12'}
        self.write({'title':'春', 'cover':{'background':['A5EE81','FFE3CA'], 'angle':55,
                                         'title':title}, 'title_effect':'wave'})
        render(self.src, self.out)
        slide = Presentation(self.out).slides[0]
        self.assertEqual(slide.background.fill.gradient_angle, 55)
        self.assertEqual(slide._element.xpath('.//p:bg//a:gs/a:srgbClr/@val'), ['A5EE81','FFE3CA'])
        self.assertTrue(slide._element.xpath('.//a:prstTxWarp'))
        self.assertFalse(slide._element.xpath('.//a:outerShdw'))
        self.write({'title':'春', 'image':'scene.png', 'cover':{'title':title}})
        out = self.root / 'photo.pptx'
        render(self.src, out)
        self.assertEqual(Presentation(out).slides[0].shapes[0].image.blob,
                         (self.root / 'scene.png').read_bytes())

    def test_invalid_cover(self):
        title = {'box':[1,1,8,2], 'color':'010203'}
        cover = {'title':title, 'background':'abcdef'}
        for changes in [{'layout':'plain'}, {'style':'desktop'}, {'body':'副题'},
                        {'image':'scene.png'}, {'cover':{'title':title}},
                        {'cover':{**cover,'title':{**title,'box':[9,0,2,1]}}},
                        {'cover':{**cover,'background':'XYZ'}},
                        {'clipart':{'a':{'src':'@sun','x':8,'y':1,'width':4}}}]:
            self.write({'title':'春', 'cover':cover, **changes})
            with self.assertRaises(ValueError):
                render(self.src, self.out)

    def test_free_composition_lesson(self):
        from scripts.check_layouts import inspect, repeated_runs
        render(ROOT / 'examples/letter.json', self.out)
        deck = Presentation(self.out)
        self.assertEqual(len(deck.slides), 5)
        self.assertEqual(deck.slide_width * 3, deck.slide_height * 4)
        question = deck.slides[2]
        self.assertEqual([s.text for s in question.shapes], ['画呢？'])
        self.assertTrue(deck.slides[0]._element.xpath('.//a:prstTxWarp'))
        demo = deck.slides[3]
        by_id = {str(s.shape_id): s.name for s in demo.shapes}
        order = demo._element.xpath('.//p:set//p:spTgt/@spid')
        self.assertEqual([by_id[key] for key in order], ['添加', '答案', '红圈'])
        self.assertEqual(demo.shapes[-1].shape_type, MSO_SHAPE_TYPE.AUTO_SHAPE)
        self.assertTrue(demo.shapes[-1]._element.xpath('./p:spPr/a:noFill'))
        self.assertEqual(demo.shapes[-2].text, '春天.jpg')
        computer = deck.slides[4].shapes[0]
        self.assertGreater(computer.width, deck.slide_width / 2)
        self.assertEqual(computer.image.blob, (ROOT / 'assets/clipart/computer.gif').read_bytes())
        self.assertEqual(list(repeated_runs(inspect(self.out))), [])

    def test_mix_free_and_preset(self):
        pages = [{'layout': 'free', 'layers': {
            'title': {'src': '@disk', 'x': 1, 'y': 2, 'width': 4}},
            'on_click': ['layer:title']}, {'title': '下一页', 'on_click': ['title']}]
        self.src.write_text(json.dumps({'slides': pages}), encoding='utf-8')
        render(self.src, self.out)
        for slide in Presentation(self.out).slides:
            self.assertEqual(slide._element.xpath('.//p:spTgt/@spid'), [str(slide.shapes[0].shape_id)])

    def test_free_invalid_layers(self):
        text = {'text': '题', 'box': [1, 1, 3, 1], 'color': '901010'}
        page = {'layout': 'free', 'layers': {'问题': text}}
        for change in [{'title': '题'}, {'body': '隐藏'}, {'layers': {}}, {'layers': []},
                       {'on_click': ['layer:回答']}, {'on_click': ['layer:问题'] * 2},
                       {'background': '111111', 'image': 'missing.jpg'},
                       {'angle': 90}, {'layout': 'reading'}, {'style': 'desktop'}]:
            self.write({**page, **change})
            with self.assertRaisesRegex(ValueError, '第 1 页'):
                render(self.src, self.out)
        for layer in [{**text, 'shape': 'oval'}, {**text, 'box': [0, 5, 4, 3]},
                      {'src': '../bad.gif', 'x': 0, 'y': 0}, {**text, 'font': False},
                      {'shape': 'oval', 'box': [1, 1, 2, 1]},
                      {'shape': 'arrow', 'box': [1, 1, 2, 1], 'line': '000000', 'weight': -1}]:
            self.write({'layout': 'free', 'layers': {'问题': layer}})
            with self.assertRaisesRegex(ValueError, '图层 问题'):
                render(self.src, self.out)
        self.assertFalse(self.out.exists())

    def test_layout_review_ignores_new_colors_and_stickers(self):
        from scripts.check_layouts import inspect, repeated_runs
        pages = [{'layout': 'free', 'background': color, 'layers': {
            '提问': {'text': '下一步呢？', 'box': [1, 1, 8, 2], 'color': '232323'},
            '图': {'src': src, 'x': x, 'y': 6}}}
            for color, src, x in [('DDDDFF', '@sun', 0), ('DDFFDD', '@book', 4),
                                  ('FFDDDD', '@fish', 8)]]
        self.src.write_text(json.dumps({'slides': pages + [{'title': '下课', 'layout': 'closing'}]}))
        render(self.src, self.out)
        before = self.out.read_bytes()
        self.assertEqual(list(repeated_runs(inspect(self.out))), [(1, 3)])
        self.assertEqual(self.out.read_bytes(), before)
