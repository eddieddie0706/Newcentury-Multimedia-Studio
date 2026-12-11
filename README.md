# 多媒体演示大师 2003

**技术有限，热情无限。**

多媒体演示大师 2003 以 2000 年代至 2010 年代初中国大陆校园的电教课件为参照，制作和改造可编辑的 4:3 PowerPoint。可以用来做课件，也可以做品牌介绍、培训、汇报和个人展示。

一张普通的风景照可以铺满封面，正文照常用宋体，讲到关键处再加一行红字或一根箭头。介绍一家电动车公司时，照样按公司沿革、产品和渠道来讲。听众和用途决定内容怎么组织，电教课件的味道留在画幅、字形、图文摆法和逐页讲解的节奏里。

## 给其他 AI 助手使用

把 [项目仓库](https://github.com/eddieddie0706/Newcentury-Multimedia-Studio) 和任务一起交给助手。仓库目前是私有的，助手使用的 GitHub 连接需要有读取权限。也可以提供完整项目 ZIP，让助手解压到工作目录。拿到文件后，可以直接从仓库根目录开始。

把下面这段发给助手，填上实际的听众和用途，并附上原稿或素材。

> 请用「多媒体演示大师 2003」制作或改造这份演示文稿。听众是【填写听众】，用途是【填写用途】。先读 `SKILL.md`、`DESIGN_PHILOSOPHY.md` 和 `references/design-decisions.md`，需要版式细节时再查 `references/direction.md`。按实际听众和用途组织内容，保留原稿的事实、数字、单位和附录。用可独立编辑的文字、照片和标注，交付一份 4:3 的 `.pptx`。
>
> 新建基础页面时，参考 `examples/classroom.json` 编写自己的 JSON，再运行 `python scripts/render.py deck.json deck.pptx`。改造已有 PPT 时，在副本上编辑，使用能保留图表、备注和动画的工具。交付前核对页数、画幅、文字可编辑性和放映效果。

## 运行 PowerPoint 示例

仓库附带一个从 JSON 生成基础页面的 Python 脚本。下面的命令会生成六页可编辑的《把放学写具体》，画幅固定为 4:3（10 × 7.5 英寸）。在仓库根目录运行。

```sh
python -m pip install -r requirements.txt
python scripts/render.py examples/classroom.json lesson.pptx
```

可以用普通讲解页、浅黄底朗读页和深蓝底结束页组织内容。需要风景背景时使用 `scenery`，图片路径相对于 JSON 文件所在目录。想试试自己的内容，可以从 [课堂示例 JSON](examples/classroom.json) 开始改。

### 动态 GIF 样例

[《地球在转动》PPTX](examples/gif-demo.pptx) 的右上角嵌入了 36 帧的循环 GIF。下载后用桌面版 PowerPoint 进入幻灯片放映，即可查看转动效果。[微软放映说明](https://support.microsoft.com/en-us/powerpoint/add-an-animated-gif-to-a-slide)

在仓库根目录运行下面的命令重现样例。校园版的 `clipart` 接受 GIF，`tr` 是右上角，路径以 JSON 所在目录为准。[样例 JSON](examples/gif-demo.json)

```sh
python scripts/render.py examples/gif-demo.json earth.pptx
```

样例保留了 Christian Janoff 制作的 GIF 原文件。Wikimedia Commons 将它列为公有领域。[GIF 原文件](examples/globe.gif) · [来源及许可](https://commons.wikimedia.org/wiki/File:Globe.gif)

## 设计参考

- 了解项目从哪里来，以及风景照、艺术字和逐次出现怎样配合讲解。[设计宣言](DESIGN_PHILOSOPHY.md)
- 按听众、用途和页面任务决定用什么版式与素材。[页面设计指南](references/direction.md) · [设计判断示例](references/design-decisions.md)
- 查找动态剪贴画候选和来源记录。公开发布时选用原创或许可明确的素材。[动态素材研究目录](assets/research/gallery.html)
