# ``DocumentationExtension``

定义文档扩展文件中的内容是替换源代码内的文档，还是对其进行补充（默认）。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - mergeBehavior: 值 `override` 表示用扩展文件的内容替换源代码内的文档。（**必需**）

## 概述

默认情况下，文档扩展文件中的内容会添加在该符号源代码内文档的内容之后。

Swift 框架和包的 API 通常使用位于源代码中、紧挨着 API 本身的注释来编写文档。在某些情况下，你可能希望用专门的文档扩展文件中的内容来补充或替换源代码内的文档。要了解这一过程，请参阅 <doc:adding-supplemental-content-to-a-documentation-catalog>。

在文档扩展文件中，将 `DocumentationExtension` 指令放在 `Metadata` 指令中。将 `mergeBehavior` 参数设为 `append` 或 `override`，以表明扩展文件的内容是补充还是替换源代码内的文档。

```
@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}
```

> Note:
> 你可以指定 `append` 合并行为，但它的效果与不定义 `@DocumentationExtension` 相同，并且会产生警告。

### 容器元素

以下项目可以包含文档扩展元素：

- ``Metadata``

<!-- Copyright (c) 2021-2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->
