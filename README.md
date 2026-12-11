# Chinese Dreamcore PPT · 放学以后

给 AI 助手的中式梦核演示设计指南，附可独立运行的短文本 PowerPoint 生成器。项目名为 chinese-dreamcore-ppt。所有课件固定输出为 4:3（10 × 7.5 英寸）。旧版 JSON 中的 ratio 字段仍可读取，但不会改变画幅。

同一句“请最后离开的同学关好窗户。”放在两种不同的媒介里。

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
