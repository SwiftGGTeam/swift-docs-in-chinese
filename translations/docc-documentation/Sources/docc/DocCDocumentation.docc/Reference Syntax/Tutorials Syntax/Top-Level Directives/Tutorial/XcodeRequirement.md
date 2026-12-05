# ``docc/XcodeRequirement``

列出教程所需的 Xcode 版本，并提供下载链接。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - title: 教程所需的 Xcode 名称和版本。例如：“Xcode 13”。（**必需**）
    - destination: 用于下载所需 Xcode 版本的 URL。（**必需**）

## 概述

如果读者需要特定版本的 Xcode 才能跟着教程页面（`Tutorial`）操作，请使用 `XcodeRequirement` 指令注明这一要求并提供下载链接。

```
@Tutorial(time: 30) {
    @XcodeRequirement(
        title: "Xcode 13", 
        destination: "https://developer.apple.com/download/")
    
    ...

}
````

### 容器元素

以下页面可以显示 Xcode 要求：

* ``Tutorial``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
