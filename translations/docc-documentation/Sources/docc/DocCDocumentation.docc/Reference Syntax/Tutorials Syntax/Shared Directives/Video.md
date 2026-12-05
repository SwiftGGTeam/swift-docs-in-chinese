# ``docc/Video``

在教程中显示一段视频。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - source: 你的 Swift 框架或包项目中某段视频的名称和文件扩展名。（**必需**）
    - poster: 你的 Swift 框架或包项目中某张图片的名称和文件扩展名。这张图片用作视频的封面图，在视频未播放时显示。（**必需**）


## 概述

`Video` 指令在教程中显示一段视频。请提供视频的名称，以及在视频未播放时显示的封面图的名称。

```
@Video(source: "sloth-smiling.mp4", poster: "happy-sloth-frame.png")
````

视频和封面图可以放在代码库中的任何位置，但好的做法是将它们集中放在一个资源文件夹中。你可以在文档目录中创建一个 resources` 文件夹。

在代码库中，媒体文件名必须唯一。视频必须为 *.mov* 或 *.mp4* 格式。封面图必须为 *.png*、*.jpg*、*.jpeg*、*.svg* 或 *.gif* 格式。

- Tip: 为了区分教程媒体文件和参考文档媒体文件，你可能希望给媒体文件名加上 tutorial 前缀。

### 提供封面图变体

为了确保封面图在标准显示屏和高分辨率显示屏上、在浅色和深色外观模式下都有出色的效果，你可以为每张图片提供最多四个版本。

封面图文件请使用以下命名约定：

- term 标准浅色: *[filename].[extension]*，例如 *filename.png*
- term 高分辨率浅色: *[filename]@2x.[extension]*，例如 *filename@2x.png*
- term 标准深色: *[filename]~dark.[extension]*，例如 *filename~dark.png*
- term 高分辨率深色: *[filename]~dark@2x.[extension]*，例如 *filename~dark@2x.png*

在 `poster` 参数中指定图片名称时，请不要包含分辨率和外观变体后缀。例如，当你指定 `@Video(source: "sloth-smiling.mp4", poster: "happy-sloth-frame.png")` 时，系统会根据读者的环境自动显示相应的变体。如果读者在启用了深色外观模式的高分辨率显示屏上查看教程，就会显示 *happy-sloth-frame~dark@2x.png*。至少应尽量提供浅色和深色外观模式下的高分辨率变体。如果你没有提供某个变体，系统会显示最接近的匹配项。

### 容器元素

以下教程元素可以包含视频。

* ``ContentAndMedia``
* ``Intro``
* ``Step``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
