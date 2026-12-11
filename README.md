# 多媒体演示大师 2003 · 校园电教版

“下午第二节课，搬凳子，去阶梯教室。”

最先到的同学帮忙拉窗帘。幕布慢慢落下来，蓝色的电脑桌面比黑板还亮。老师把鼠标往桌沿挪了挪，问最后一排：“看得清吗？”课件打开了。后排还在挪凳子，右上角那只蝴蝶已经扇起了翅膀。

**用千禧年前后校园课件的手法，把你的材料做成可编辑的 4:3 PowerPoint。** 给 AI 助手一篇文章、一组产品资料，或者一份要改的旧 PPT，都可以从这里开始。

![《下午第二节课》实际幻灯片预览](examples/afternoon-class.gif)

*《下午第二节课》封面放映效果。空教室是为这套课件生成的场景，黑板上的题字可以改，窗边的八帧蝴蝶可以单独拖走。后两页是浅黄底的听写练习和蓝底黄字的下课页。*

[下载《下午第二节课》可编辑 PPTX](examples/afternoon-class.pptx) · [试播循环 GIF](examples/gif-demo.pptx) · [读设计随笔](DESIGN_PHILOSOPHY.md)

## 给其他 AI 助手使用

这是公开仓库。把原稿和下面的请求一起发给 Agent。美术与制作要求集中在一份文件里，可以直接读取 UTF-8 原文。需要脚本和素材时下载完整 ZIP，解压后从包含 `SKILL.md` 的目录运行。[直接读取 SKILL.md](https://raw.githubusercontent.com/eddieddie0706/Newcentury-Multimedia-Studio/main/SKILL.md) · [下载完整项目 ZIP](https://codeload.github.com/eddieddie0706/Newcentury-Multimedia-Studio/zip/refs/heads/main)

```text
请先读取项目的制作规范（UTF-8 纯文本）
https://raw.githubusercontent.com/eddieddie0706/Newcentury-Multimedia-Studio/main/SKILL.md

用「多媒体演示大师 2003」把附件做成一份给经销商看的产品介绍。
保留产品名、参数和单位。两款车放在同一页比较，用红箭头指出接口位置。
输出可编辑的 4:3 PPTX。如果附件已经是 PPT，请在副本上改，保留原有图表、备注和附录。
```

如果 Agent 报告“抓取为空”，先让它打开上面的纯文本链接。只想了解画风，读这一份就够了。需要在没有 Git 的机器上运行示例，下载 ZIP 并解压即可。

也可以只试一节作文课：“请用浅黄底宋体排出这段范文，让大家先读完。下一次点击，再圈出最能让人听见放学铃声的那个词。”

## 选一个入口

| 你手上的材料 | 从这里开始 |
|---|---|
| 一份旧 PPT，想改成校园电教风 | 把文件和听众交给 Agent，按 [SKILL.md](SKILL.md) 在副本上改。 |
| 想先看样子，动手换掉文字或照片 | 下载[阶梯教室样张](examples/afternoon-class.pptx)，直接编辑。 |
| 几段文字和几张图，想自己生成 | 在下面的课堂 JSON 里换内容，运行脚本。 |

## 在本地跑第一个例子

在仓库根目录运行。第一份是六页作文课《把放学写具体》，第二份在右上角放了一颗会转的地球。输出文件名请选择新的名字。

```sh
python -m pip install -r requirements.txt
python scripts/render.py examples/classroom.json lesson.pptx
python scripts/render.py examples/gif-demo.json earth.pptx
```

**改内容**可以从[课堂示例 JSON](examples/classroom.json)入手。基础生成器支持文字、图片和角落剪贴画。复杂图表、原生艺术字、逐次点击和返回按钮，交给支持相应对象的 PPT 编辑工具，在放映模式检查。

**试动图**可以直接打开[现成的 PPTX](examples/gif-demo.pptx)，用桌面版 PowerPoint 从当前页放映。右上角嵌入了完整的 36 帧 GIF。在 [JSON](examples/gif-demo.json) 里，`clipart.tr` 指定右上角，素材路径相对于 JSON 文件。[地球原图与公有领域说明](https://commons.wikimedia.org/wiki/File:Globe.gif) · [微软放映说明](https://support.microsoft.com/en-us/powerpoint/add-an-animated-gif-to-a-slide)

## 光盘盒上的小字

项目起名时，草稿上写过「多媒体课件制作大师」，还给想象中的光盘排过一套版名，从「V1.0 标准版」「V2.0 豪华增强版」，一路排到「V3.0 新世纪典藏版」和「V2008 奥运特别版」。今天打开的是**校园电教版**。当初想给工作室刻一张素材盘的念头，也留下了一份可以翻的目录。[新世纪多媒体素材库 · 第一辑](assets/research/gallery.html)

下课铃响了，窗边的同学把帘子拉开。幕布上的“谢 谢”一下子淡了下去。大家提起凳子往外走，老师还在讲台上，把那份课件存好。
