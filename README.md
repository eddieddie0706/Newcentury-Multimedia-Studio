# 多媒体演示大师 2003 · 校园电教版

“下午第二节课，搬凳子，去阶梯教室。”

最先到的同学帮忙拉窗帘。幕布慢慢落下来，蓝色的电脑桌面比黑板还亮。老师把鼠标往桌沿挪了挪，问最后一排：“看得清吗？”课件打开了。后排还在挪凳子，右上角那只蝴蝶已经扇起了翅膀。

**用千禧年前后校园课件的手法，把你的材料做成可编辑的 4:3 PowerPoint。** 翻出一篇旧作文、一张毕业照，或者当年班会用过的 PPT，就可以试试。

![《明天，我们毕业》实际幻灯片预览](examples/afternoon-class.gif)

*四页自动轮播。封面是可编辑的波浪艺术字，向日葵花边和扇翅膀的蝴蝶可以单独移动。下载后按 F5 放映，用鼠标翻页。*

[下载《明天，我们毕业》可编辑 PPTX](examples/afternoon-class.pptx) · [试播循环 GIF](examples/gif-demo.pptx) · [读设计随笔](DESIGN_PHILOSOPHY.md)

## 第一次上微机课

![翻书](assets/clipart/book.gif) ![花束](assets/clipart/flowers.gif) ![小电脑](assets/clipart/computer.gif) ![笑脸太阳](assets/clipart/sun.gif) ![星光](assets/clipart/stars.gif) ![红箭头](assets/clipart/arrow.gif) ![蝴蝶](assets/clipart/butterfly.gif)

“老师按了一下开关，一排排小屏幕，像开花似的，一朵一朵亮了起来。”

下载课件，从第三页开始放映。点一下鼠标，留意哪台小电脑最先亮起来。五页课件用到了百叶窗、棋盘、展开和溶解切换。上面七个 GIF 随项目提供，可以离线使用。

[下载《第一次上微机课》](examples/motion.pptx) · [查看逐页动画设置](examples/motion.json) · [打开剪贴画目录](assets/clipart)

## 同样是奖励一朵小红花

![踢腿的小红花](examples/workshop/dancing.gif)　![缎带花束](examples/workshop/bouquet.gif)　![真棒奖章](examples/workshop/medal.gif)

一年级的小红花穿着蓝皮鞋。到了家长会，老师给它扎了个缎带。等你答对一道题，它又跑到“真棒”两个字上面去了。

![转动的英语听力磁带](examples/workshop/tape.gif)　放英语听力的时候，轮到磁带的两个盘芯转了。

把这句话发给 AI 助手试试——“请从这篇课文里挑一件东西，给它想三种画法，选最有意思的一种逐帧画成透明 GIF，嵌进课件。把自制动图也给我一份。”

在项目根目录运行 `python -m examples.gif_workshop out/my-gifs` 可重画以上四枚动图。想画新题材，参考[逐帧画稿](examples/gif_workshop.py)，用[导出工具](scripts/make_gif.py)处理调色板、透明背景和循环。[从零画一枚 GIF](SKILL.md#自己画一枚-gif)

## 让 AI 助手制作或修改 PPT

**推荐使用完整项目。** 将下面这段话和你的材料一起发给助手。项目里有制作规范、可编辑的课件样张、GIF 素材和生成脚本。助手先读 `SKILL.md`，再按任务取用文件。

```text
请下载并解压「多媒体演示大师 2003 · 校园电教版」完整项目。
https://codeload.github.com/eddieddie0706/Newcentury-Multimedia-Studio/zip/refs/heads/main

先读根目录的 SKILL.md，参考 examples/afternoon-class.pptx 的版式和 examples/motion.json 的放映顺序。
根据内容挑选实物图。需要动图时，先为本课逐帧画一枚专属 GIF，再按需选用内置剪贴画。
让讲解分步展开，在章节变化处安排转场。
请按这种风格处理我提供的材料，交付可编辑的 4:3 PPTX。

如果是文字或图片，请按内容设计新课件，按需使用 scripts/render.py 和随附素材。
如果是已有 PPT，请在副本上逐页调整，保留原文、图表、备注、动画和附录。
```

**轻量用法**　只想借用画风，或助手只能读取文字时，把[制作规范原文](https://raw.githubusercontent.com/eddieddie0706/Newcentury-Multimedia-Studio/main/SKILL.md)和材料发给它，由助手用自己的 PPT 工具制作。要复用样张里的花边、蝴蝶或艺术字，请一并提供样张。

### 想先试一节作文课？

下载[完整项目 ZIP](https://codeload.github.com/eddieddie0706/Newcentury-Multimedia-Studio/zip/refs/heads/main) 后，把下面这段话发给能访问项目文件的助手。范文已经写在里面。

```text
请先读 SKILL.md，在 examples/afternoon-class.pptx 的副本上编辑。
请做一份六年级作文课《明天，我们毕业》，输出可编辑的 4:3 PPTX。

第一页用蓝天草坡、向日葵花边和波浪艺术字，右上角放一只会动的蝴蝶。
第二页保留花边，背景淡些，用深蓝宋体排出下面两段，先让同学们自己读。

　　下午第二节课，老师又叫我们搬着凳子去阶梯教室。走到半路，班长跑回来，说今天要拍毕业照，凳子得搬到操场上去。
　　照完相，我照旧把凳子搬回了教室，还把它往桌子底下推了推。

第三页摘出“我照旧把凳子搬回了教室，还把它往桌子底下推了推”，用红字提问“把‘照旧’去掉，读起来有什么不同？”
最后一页用蓝底黄字写“同学们，再见！”，底下加一行“请把凳子搬回原来的教室。”
```

## 在本地生成课件

解压项目 ZIP，在包含 `SKILL.md` 的目录运行以下命令。三个示例分别生成《把放学写具体》《地球在转动》和《第一次上微机课》。再次运行时请换个输出文件名。

```sh
python -m pip install -r requirements.txt
python scripts/render.py examples/classroom.json lesson.pptx
python scripts/render.py examples/gif-demo.json earth.pptx
python scripts/render.py examples/motion.json motion.pptx
```

**改内容**　复制[课堂示例 JSON](examples/classroom.json)，替换标题和正文。下面的例子演示波浪艺术字、双色渐变、自由定位和点击出现。把它存为 `examples/quiz.json`，与 `globe.gif` 放在一起，再运行 `python scripts/render.py examples/quiz.json quiz.pptx`。

```json
{
  "slides": [{
    "title": "地球在转动",
    "title_effect": "wave",
    "title_gradient": ["1327DC", "EC0287"],
    "body": "转一圈后，会看到什么？",
    "clipart": {"earth": {"src": "globe.gif", "x": 7.8, "y": 0.05}},
    "on_click": ["body", "clipart"]
  }]
}
```

放映时先看标题，第一次点击显示问题，第二次点击显示地球。脚本从 JSON 新建课件。修改已有 PPT、编辑复杂图表或设置跳转按钮时，请使用能直接编辑这些对象的工具。

**试动图**可以直接打开[现成的 PPTX](examples/gif-demo.pptx)，用桌面版 PowerPoint 从当前页放映。右上角嵌入了完整的 36 帧 GIF。在 [JSON](examples/gif-demo.json) 里，`clipart.tr` 指定右上角，素材路径相对于 JSON 文件。[地球原图与公有领域说明](https://commons.wikimedia.org/wiki/File:Globe.gif) · [微软放映说明](https://support.microsoft.com/en-us/powerpoint/add-an-animated-gif-to-a-slide)

**换一张剪贴画**　在 JSON 里试试 `"clipart":{"bl":"@flowers","tr":"@computer"}`。给这一页加上 `"transition":"blinds"` 和 `"on_click":[{"target":"clipart:tr","effect":"box"},"body"]`，翻页时百叶窗展开，花束先留在左下角。点一下显示小电脑，再点一下显示正文。[查看全部效果和参数](SKILL.md)

## 光盘盒上的小字

项目起名时，草稿上写过「多媒体课件制作大师」，还给想象中的光盘排过一套版名，从「V1.0 标准版」「V2.0 豪华增强版」，一路排到「V3.0 新世纪典藏版」和「V2008 奥运特别版」。今天打开的是**校园电教版**。当初想给工作室刻一张素材盘的念头，也留下了一份可以翻的目录。[新世纪多媒体素材库 · 第一辑](assets/research/gallery.html)

下课铃响了，窗边的同学把帘子拉开。幕布上的“谢 谢”一下子淡了下去。大家提起凳子往外走，老师还在讲台上，把那份课件存好。

---

**新世纪多媒体工作室　荣誉出品**  
New Century Multimedia Studio  
技术有限，热情无限。

## 版权与许可

- 项目代码采用 [MIT 许可](LICENSE)。
- `README.md`、`DESIGN_PHILOSOPHY.md`、`SKILL.md` 及 `examples/afternoon-class.pptx` 内嵌的原创美术（蝴蝶、向日葵、太阳）、`assets/clipart/` 和 `examples/workshop/` 下的原创 GIF 及 `examples/meadow.jpg` 采用 [CC BY-SA 4.0 署名－相同方式共享许可](https://creativecommons.org/licenses/by-sa/4.0/)。
- `examples/globe.gif` 来自 Wikimedia Commons，属于公有领域。[原图与来源说明](https://commons.wikimedia.org/wiki/File:Globe.gif)
