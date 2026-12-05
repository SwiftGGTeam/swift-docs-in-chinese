# ``Metadata``

使用元数据指令来指示 DocC 如何构建特定的文档文件。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

将 `Metadata` 指令与其他指令配合使用，可以配置特定文档文件的构建方式。请将该指令放在文档页面的标题之后。

将它与 ``DocumentationExtension`` 指令配合使用，可以用文档扩展文件的内容替换源代码内的文档。

```
# ``SlothCreator/Sloth``

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}
```

对于没有任何框架文档或其他顶层页面的文档目录（“.docc”目录），将 `Metadata` 指令与 ``TechnologyRoot`` 指令配合使用，可以自定义哪篇文章作为顶层页面。

将 `Metadata` 指令与 ``DisplayName`` 指令配合使用，可以配置符号的文档页面使用自定义的显示名称。

```
# ``SlothCreator``

@Metadata {
    @DisplayName("Sloth Creator")
}
```

将 `Metadata` 指令与 ``TitleHeading`` 指令配合使用，可以配置页面标题眉的文本。

```
# ``SlothCreator``

@Metadata {
    @TitleHeading("Release Notes")
}
```

从 6.0 版本开始，可以将 `Metadata` 指令与一个或多个 ``Redirected`` 指令配合使用，为页面添加额外的 URL。
```
# ``SlothCreator``

@Metadata {
    @Redirected(from: "old/path/to/page")
    @Redirected(from: "another/old/path/to/page")
}
```

> Note: 从 6.0 版本开始，@Redirected 可以作为 @Metadata 的子指令使用。在之前的版本中，@Redirected 必须作为顶层指令使用。

### 在文档注释中使用

你可以在文档注释中指定 `@Metadata` 配置，用来指定 ``Available`` 指令。文档注释中不支持其他元数据指令。

> Note: 不要同时在符号的文档注释和它的文档扩展文件中指定 `@Metadata` 指令。如果两处都有，DocC 会选用文档扩展中的那个，并丢弃文档注释中的那个。

> Earlier versions: 在 Swift-DocC 6.1 之前，文档注释中不支持 `@Metadata`。

## Topics

### 扩展或覆盖源代码文档

- ``DocumentationExtension``

### 创建顶层技术页面

- ``TechnologyRoot``

### 自定义页面的呈现方式

- ``DisplayName``
- ``PageImage``
- ``PageKind``
- ``PageColor``
- ``CallToAction``
- ``TitleHeading``

### 自定义文章的语言

- ``SupportedLanguage``
- ``AlternateRepresentation``

### 自定义页面的可用性信息

- ``Available``
- ``DeprecationSummary``

### 为页面指定额外的 URL

- ``Redirected``

> Note: 从 6.0 版本开始，@Redirected 可以作为 @Metadata 的子指令使用。在之前的版本中，@Redirected 必须作为顶层指令使用。

<!-- Copyright (c) 2021-2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->
