# 多媒体演示大师 2003 · 校园电教版

**技术有限，热情无限。** 从小学公开课到中学语文、理科探究和教师汇报。[设计宣言](DESIGN_PHILOSOPHY.md)及[设计判断指南](references/design-decisions.md)

公开版使用原创示例和来源许可明确的素材。原课件、截图、录屏以及从原件提取的素材保留在本地研究资料中。发布时检查仓库历史、示例文件和下载附件。

## 一节课可以有几种样子

运行 `python scripts/render.py examples/classroom.json lesson.pptx`，试读一节《把放学写具体》。校园页的 layout 可选 classic（旧版渐变）、reading（浅黄底范文）、plain（白底红题）、closing（蓝底黄字）或 scenery（自备照片配红蓝字）。省略时沿用 classic。若要试风景页，给示例的提问页设置 `"layout":"scenery","image":"湖边.jpg"`，并把照片放在 JSON 旁。先检查背景明暗是否适合文字。长文超出一页时脚本会提示拆页，请在段落处手动拆分。

给 AI 助手的中式梦核演示设计指南，附可独立运行的短文本 PowerPoint 生成器。项目名为 chinese-dreamcore-ppt。所有课件固定输出为 4:3（10 × 7.5 英寸）。旧版 JSON 中的 ratio 字段仍可读取，但不会改变画幅。

## 把剪贴画一张张贴上去

在 JSON 所在目录放入自己的素材，按下例填写一页。image 是可选背景，clipart 的 tl、tr、bl、br 分别对应左上、右上、左下、右下。每个角可以单独省略，支持 GIF、BMP、PNG 和 JPEG。剪贴画按比例缩放，作为独立图片插入。动态 GIF 保留原始文件，播放效果取决于放映软件。

```json
{
  "slides": [{
    "title": "小小智能助手本领大",
    "body": "三年二班　信息技术公开课",
    "image": "草地.jpg",
    "clipart": {"tl": "太阳.gif", "tr": "蝴蝶.gif", "bl": "小博士.bmp", "br": "翻书.png"}
  }]
}
```

以下是早期基础排版样例，未添加独立剪贴画。旧电脑与家庭录像模式保留供后续研究。

| 班主任的最后一页课件 | 微机室里的值日记录 |
|---|---|
| ![课件](examples/school.png) | ![窗口](examples/desktop.png) |

## 交给助手

让支持本地技能的助手读取本目录的 SKILL.md 和 references/direction.md。安装方式由宿主决定。也可以直接让代码助手在仓库根目录执行下面的请求。

> 读 SKILL.md。请把这份活动通知做成 2000 年前后县城少年宫的课件。用本来的活动日期和报名条件，保留联系电话。前两页像当年真实的投影课件，最后一页回到空教室。没有现场照片时，用纯文字课件收尾。输出可编辑 PPTX。

改造现有演示文稿时，助手负责读取、判断和编辑。脚本仅接收 JSON，不直接解析旧 PPT，也不自动写稿或生成照片。

## 本地运行

建议使用 Python 3.11 或 3.12，在仓库根目录运行。使用独立虚拟环境可避免影响其他项目。

```sh
python -m pip install -r requirements.txt
python scripts/render.py examples/summer.json school.pptx
python scripts/render.py examples/summer.json desktop.pptx --style desktop
python -m unittest discover -s tests -v
```

按 examples/summer.json 准备内容。顶层 style 给出默认媒介，单页 style 可覆盖，命令行 --style 优先级最高。每页 title 必填，body 可省略，换行请写成 \n。文字过长时拆页。输出文件存在时请更换文件名。

把下面的示例保存为与自有照片 classroom.jpg 同目录的 JSON，即可试用 dv。示例中的时间为虚构场景。照片只允许本目录及其子目录内的 JPG、PNG。school 可选配明亮且中间留白的背景照片，desktop 只接收文字，dv 必须有图，stamp 可选。所有照片居中裁满。

```json
{
  "style": "dv",
  "slides": [{
    "image": "classroom.jpg",
    "stamp": "2004.07.02 16:30",
    "title": "放学以后",
    "body": "请最后离开的同学关好窗户。"
  }]
}
```

## 设计与验收

在 references/direction.md 调整场景、叙事和取舍，在 scripts/render.py 调整版式。tests 负责检查文字保留、页面边界、裁切和错误处理。预览来自样例第 3 页。字体使用黑体、楷体、宋体等系统字体，未嵌入。请在播放设备复核字形、对比度、换行和实际投影效果。旧窗口是静态装饰。项目不附第三方照片或字体。
