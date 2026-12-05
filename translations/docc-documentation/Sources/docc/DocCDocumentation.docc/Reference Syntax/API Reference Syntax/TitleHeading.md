# ``docc/TitleHeading``

为指定的文档页面设置标题眉的指令。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - heading: 自定义标题眉的文本。

## 概述

将 `TitleHeading` 指令放在 `Metadata` 指令中，可以配置文档页面显示自定义的标题眉。借助自定义标题眉，以及自定义的[页面图标](doc:PageImage)和[页面颜色](doc:PageColor)，你可以创建文章之外的自定义页面类型。

标题眉（title heading）也称为页面眉题（eyebrow）或引题（kicker）。

```
# ``SlothCreator``

@Metadata {
    @TitleHeading("Release Notes")
}
```

自定义标题眉会代替页面类型显示在页面顶部。
### 容器元素

以下项目可以包含标题眉元素：

@Links(visualStyle: list) {
   - ``Metadata``
}

<!-- Copyright (c) 2023 Apple Inc and the Swift Project authors. All Rights Reserved. -->
