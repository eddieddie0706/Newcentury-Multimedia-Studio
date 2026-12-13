# 多媒体演示大师 2003 · 校园电教版

“下午第二节课，搬凳子，去阶梯教室。”

最先到的同学帮忙拉窗帘。幕布慢慢落下来，蓝色的电脑桌面比黑板还亮。老师把鼠标往桌沿挪了挪，问最后一排：“看得清吗？”课件打开了。后排还在挪凳子，右上角那只蝴蝶已经扇起了翅膀。

**用千禧年前后校园课件的手法，把你的材料做成可编辑的 4:3 PowerPoint。** 翻出一篇旧作文、一张毕业照，或者当年班会用过的 PPT，就可以试试。

![《明天，我们毕业》实际幻灯片预览](examples/afternoon-class.gif)

[下载《明天，我们毕业》](examples/afternoon-class.pptx)　·　[下载完整项目 ZIP](https://codeload.github.com/eddieddie0706/Newcentury-Multimedia-Studio/zip/refs/heads/main)　·　[读设计哲学](DESIGN_PHILOSOPHY.md)

## 把这段话和你的材料一起发给 AI 助手

推荐使用完整项目。助手可以按原稿自由设计封面，调用脚本做艺术字和点击动画，也可以为这堂课单独画一枚 GIF。

```text
请下载并解压「多媒体演示大师 2003 · 校园电教版」
https://codeload.github.com/eddieddie0706/Newcentury-Multimedia-Studio/zip/refs/heads/main

先读根目录的 SKILL.md 和我的材料，交付可编辑的 4:3 PPTX。
请从材料中找一个独特的细节，自由决定封面配色、题字和构图。
构思两种构图，选最贴合内容的一种制作。样张供查阅制作手法。

用文字或图片新建课件时，按内容安排插图和分步讲解，按需调用 scripts/render.py。
需要动图时，从材料里挑一个有趣的动作，逐帧画成透明 GIF 嵌入课件。
若附件是已有 PPT，请在副本上逐页调整，保留原文、图表、备注、动画和附录。
```

助手只能读文字时，可以把[制作规范原文](https://raw.githubusercontent.com/eddieddie0706/Newcentury-Multimedia-Studio/main/SKILL.md)和原稿发给它，用它自己的 PPT 工具制作。

## 先放一遍看看

| 打开课件 | 试一试 |
| --- | --- |
| [明天，我们毕业](examples/afternoon-class.pptx) | 把封面上的班级改成你当年的班级。拖一拖那排向日葵，改一改波浪艺术字。 |
| [第一次上微机课](examples/motion.pptx) | 从第三页放映，点一下鼠标。三台小电脑，哪一台先亮？ |
| [地球在转动](examples/gif-demo.pptx) | 从第一页放映，看右上角的地球转一圈。 |

[按场景挑选 33 枚离线剪贴画](assets/clipart/)　·　[查看调用方法](SKILL.md#gif闪烁和点击分别怎样做)

<details>
<summary>自己动手做课件和 GIF</summary>

解压项目，在包含 `SKILL.md` 的目录运行。再次生成时换一个输出文件名或目录。

```sh
python -m pip install -r requirements.txt
python scripts/render.py examples/classroom.json lesson.pptx
python scripts/render.py examples/motion.json motion.pptx
python scripts/render.py examples/gif-demo.json earth.pptx
python -m examples.gif_workshop out/my-gifs
```

**换内容**　复制[作文课示例 JSON](examples/classroom.json)，替换标题和正文。想让图片依次出现，参考[微机课的点击顺序](examples/motion.json)。生成器从 JSON 新建课件，修改旧稿请用能编辑原有对象的 PPT 工具。

**做动图**　最后一条命令会画出三种小红花和一盘磁带。想换题材，可以从[画一支会跳的粉笔](SKILL.md#自己画一枚-gif)开始。把成品放在 JSON 同目录，在页面中写入 `"clipart":{"br":"chalk.gif"}`，它就会出现在右下角。

[动图样本](examples/workshop/)　·　[逐帧画稿](examples/gif_workshop.py)　·　[素材来源目录](assets/research/gallery.html)

</details>

<details>
<summary>版权与许可</summary>

- 项目代码采用 [MIT 许可](LICENSE)。
- `README.md`、`DESIGN_PHILOSOPHY.md`、`SKILL.md` 及 `examples/afternoon-class.pptx` 内嵌的原创美术（蝴蝶、向日葵、太阳）、`assets/clipart/` 和 `examples/workshop/` 下的原创 GIF 及 `examples/meadow.jpg` 采用 [CC BY-SA 4.0 署名－相同方式共享许可](https://creativecommons.org/licenses/by-sa/4.0/)。
- `examples/globe.gif` 来自 Wikimedia Commons，属于公有领域。[原图与来源说明](https://commons.wikimedia.org/wiki/File:Globe.gif)

</details>

## 光盘盒上的小字

最早那张草稿上写的是「多媒体课件制作大师」。软件还没做出来，光盘盒上的版名倒是排了好几代。从「V1.0 标准版」「V2.0 豪华增强版」，一直排到「V3.0 新世纪典藏版」和「V2008 奥运特别版」。你手里这张，叫「校园电教版」。

下课铃响了，窗边的同学把帘子拉开。幕布上的“谢 谢”一下子淡了下去。大家提起凳子往外走，老师还在讲台上，把那份课件存好。

**新世纪多媒体工作室　荣誉出品**<br>
New Century Multimedia Studio<br>
技术有限，热情无限。
