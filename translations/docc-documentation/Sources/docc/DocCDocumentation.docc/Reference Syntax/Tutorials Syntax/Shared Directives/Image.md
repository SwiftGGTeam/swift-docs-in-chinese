# ``docc/Image``

在教程中显示一张图片。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - source: 文档目录（“.docc”目录）中某张图片的名称。（**必需**）

      省略外观（例如 `~dark`）和显示比例（例如 `@2x`）部分。文件扩展名部分（例如 `.png`）是可选的，可以省略。有关图片文件名各组成部分的更多信息，请参阅 <doc:adding-images>。

      如果图片名称包含空白字符、逗号（`,`）或冒号（`:`），你需要用引号（`"`）将其括起来。
    - alt: 供屏幕阅读器使用、用于描述图片的替代文本。（**必需**）

## 概述

`Image` 指令在教程中显示一张图片。请提供图片的名称，以及足够详细地描述该图片的替代文本，以便屏幕阅读器为失明或视力低下的人朗读这段文本。

```
@Image(source: overview-hero, alt: "An illustration of a sleeping sloth, hanging from a tree branch.”)
````

图片可以放在文档目录（“.docc”目录）中的任何位置，但好的做法是使用子目录来组织文档中的内容和资源。无论在目录中如何组织，每张图片都需要有唯一的名称。

支持的图片文件扩展名为 `png`、`jpg`、`jpeg`、`svg` 和 `gif`。

- Tip: 为了区分教程图片和参考文档图片，你可能希望给图片文件名加上“tutorial”前缀。

### 提供图片变体

为了确保图片在标准显示屏和高分辨率显示屏上、在浅色和深色外观模式下都能良好渲染，你可以在图片文件名中加入特定的组成部分，为每张图片提供适配外观和显示比例的版本。

![一个图片文件名被拆分为四个带标注的部分，以突出显示各个组成部分。从左到右依次为图片名称、外观模式、显示比例和文件扩展名。](docc-image-filename)

例如，以下都是有效的 DocC 图片文件名：

- term `sloth.png`: 与所有外观模式和显示比例都无关的图片。
- term `sloth~dark.png`: 专用于深色模式、但与显示比例无关的图片。
- term `sloth~dark@2x.png`: 专用于深色模式和 2× 显示比例的图片。

为 `source` 参数指定图片名称时，请省略外观和显示比例部分。例如，如果你写的是 `@Image(source: overview-hero, alt: " ... ")`，而读者在**启用了深色外观模式的显示屏上**查看该教程页面，系统就会显示 *overview-hero~dark@2x.png*。

至少应尽量提供**浅色和深色外观模式下**的高分辨率变体。如果你没有提供与读者环境相匹配的变体，系统会显示最接近的图片变体。

### 容器元素

以下教程元素可以包含图片。

* ``Chapter``
* ``Choice``
* ``ContentAndMedia``
* ``Intro``
* ``Step``
* ``Tutorial``
* ``Volume``

<!-- Copyright (c) 2021-2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->
