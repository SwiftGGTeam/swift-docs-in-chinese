# 发布 Swift 包

共享包的某个特定版本。

## 概述

Swift 包管理器要求远程共享的包是一个单独的 Git 仓库，带有符合完整语义化版本的标签，并且仓库根目录中有 `Package.swift` 清单。

<!-- TODO: need a reference to sharing a dependency through a swift registry -->

要发布托管在 Git 仓库中的包，请创建并推送一个语义化版本标签。Swift 包管理器要求标签是完整的语义化版本，即标签中包含主版本号、次版本号和修订号。

以下命令演示了如何添加标签 `1.0.0` 并将标签推送到远程仓库：

```bash
$ git tag 1.0.0
$ git push origin --tags
```

> Warning: Swift 包管理器不会把 `1.0` 形式的标签识别为完整的语义化版本。请包含全部三个整数，分别表示主版本号、次版本号和修订号。

打好标签之后，其他包就可以通过你的源代码仓库依赖你所标记的包。[github.com/apple/example-package-playingcard](https://github.com/apple/example-package-playingcard/) 是一个已发布的包的示例，它提供了多个发布版本。

要进一步了解如何向包中添加依赖，请阅读 <doc:AddingDependencies>。
