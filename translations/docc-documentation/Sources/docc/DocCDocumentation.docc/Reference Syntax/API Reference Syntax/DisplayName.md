# ``docc/DisplayName``

配置符号的文档页面以及所有对该页面的引用，使其显示自定义名称而不是符号名称。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - name: 自定义的显示名称。
    - style: 用于格式化符号显示名称的文本样式。值 `conceptual`（默认值）表示非等宽的纯文本样式。值 `symbol` 表示等宽文本样式。（**可选**）

## 概述

将 `DisplayName` 指令放在 `Metadata` 指令中，可以配置符号的文档页面以及所有对该页面的引用，使其显示自定义名称。

```
# ``SlothCreator``

@Metadata {
    @DisplayName("Sloth Creator")
}
```

在以下位置，自定义显示名称会代替符号名称出现：

- 符号页面的主标题
- 导航器层级结构
- 符号页面及其子符号页面的面包屑导航
- 任何包含指向该符号页面链接的链接文本

> Note: 自定义符号页面的名称不会改变该页面的 URL。

默认情况下，自定义显示名称不以等宽文本样式渲染。要保留引用 API 时通常使用的等宽文本样式，请为可选的 `style` 参数指定值 `symbol`：

```
# ``SlothCreator``

@Metadata {
    @DisplayName("Sloth Creator", style: symbol)
}
```

> Note: 向非符号页面添加 `DisplayName` 指令会产生警告。

### 容器元素

以下项目可以包含显示名称元素：

- ``Metadata``

<!-- Copyright (c) 2022 Apple Inc and the Swift Project authors. All Rights Reserved. -->
