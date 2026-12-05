# 向其他开发者分发文档

将文档托管在 Web 服务器上来共享它。

## 概述

一旦你创建了 Swift 框架或包，DocC 就可以为代码库中的公开类型生成结构化的文档。无论你的源文件中只有文档注释，还是你精心打造了包含文章和教程的完整学习体验，都可以轻松地与其他开发者共享代码库中的文档。

要共享文档，你需要创建一个文档归档（documentation archive）。它是一个自包含的包，含有所需的一切，包括：

- 由源代码注释、文章、教程和资源编译而成的文档
- 一个用于渲染文档的单页 Web App

分发文档包括以下步骤：

1. 使用 `docc` 命令行工具导出文档。
2. 将文档托管在网站上进行共享。

### 生成可发布的文档归档

要为 Swift 包创建文档归档，请使用 [SwiftPM DocC 插件](https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/)，或者使用 Xcode 的 *Build Documentation* 命令。

或者，也可以直接使用 `docc` 命令行工具，例如：

```shell 
docc convert MyNewPackage.docc \
  --fallback-display-name MyNewPackage \
  --fallback-bundle-identifier com.example.MyNewPackage \
  --fallback-bundle-version 1 \
  --additional-symbol-graph-dir .build \
  --output-dir MyNewPackage.doccarchive
```

#### 包含指向项目源代码的链接

当文档的受众可以访问你的项目源代码时（例如托管在 GitHub 上的开源项目），可以考虑配置 DocC，让它自动加入指向项目中符号声明的链接。

例如，在下面的屏幕截图中，声明下方的“ParsableCommand.swift”链接会跳转到项目 GitHub 仓库中的 `ParsableCommand` 声明。

![一个 DocC 文档页面，显示名为 ParsableCommand 的符号的标题和声明。声明下方有一个带有 Swift 图标和文件名 ParsableCommand.swift 的链接](link-to-source.png)

要配置 DocC 生成指向项目源代码的链接，请像下面这样使用源代码服务配置标志：

**GitHub**
```bash
docc convert […] \
    --source-service github \
    --source-service-base-url https://github.com/<org>/<repo>/blob/<branch> \
    --checkout-path <absolute path to local checkout>
```

**GitLab**
```bash
docc convert […] \
    --source-service gitlab \
    --source-service-base-url https://gitlab.com/<org>/<repo>/-/tree/<branch> \
    --checkout-path <absolute path to local checkout>
```

**BitBucket**
```bash
docc convert […] \
    --source-service bitbucket \
    --source-service-base-url https://bitbucket.org/<org>/<repo>/src/<branch> \
    --checkout-path <absolute path to local checkout>
```

> Note: `--checkout-path` 选项需要的是包检出位置的绝对路径，而不是相对路径。

如果你使用的是 SwiftPM DocC 插件，也可以将这些参数提供给 `swift package generate-documentation`；在 Xcode 中构建时，则可以通过 `OTHER_DOCC_FLAGS` 构建设置提供。

### 直接将文档归档发送给开发者

由于文档归档是一个自包含的包，你可以轻松地与其他开发者共享它。例如，你可以像普通文档一样通过电子邮件发送它，将它随框架或包的二进制发行版一起提供，或者让人们可以从网站上下载它。

要移除导入的文档归档，请将指针放在该项目上以显示“更多”按钮，然后选择“移除”。

### 在网站上托管文档归档

DocC 导出文档归档时，会在包中加入一个单页 Web App。这个 Web App 会将文档内容渲染为 HTML，让你可以将文档归档托管在 Web 服务器上。

对于参考文档和文章，Web App 使用以 `/documentation` 开头的 URL 路径；对于教程，URL 路径以 `/tutorials` 开头。例如，如果项目包含一个名为 `MyNewProtocol` 的协议，用于查看 `MyNewPackage` 文档的 URL 可能类似于：

```
https://www.example.com/documentation/MyNewPackage/MyNewProtocol
```

#### 使用文件服务器托管文档归档

对于使用 Swift 5.7 及更高版本工具链中的 DocC 创建的文档归档，你可以使用普通的文件服务器来托管。默认情况下，服务器将文档托管在网站的根路径下，就像上面的“MyNewPackage”示例一样。要将文档托管在特定的子路径下，请在构建文档归档时，为 `--hosting-base-path` 选项传入自定义的托管基础路径。

```shell 
docc convert MyNewPackage.docc \
  --additional-symbol-graph-dir .build \
  --output-dir MyNewPackage.doccarchive \
  --hosting-base-path MyProject/Base/Path 
```

DocC 会在每个文档页面的路径前加上所提供的托管基础路径。例如，用于查看 `MyNewPackage` 文档中 `MyNewProtocol` 协议的 URL 可能类似于：

```
https://www.example.com/MyProject/Base/Path/documentation/MyNewPackage/MyNewProtocol
                        ╰────────┬────────╯
                       your custom base path
```

[使用 SwiftPM DocC 插件构建文档][plugin-docs]时，也可以通过 `--hosting-base-path` 选项配置基础路径；在 Xcode 中构建文档时，则可以通过 `DOCC_HOSTING_BASE_PATH` 构建设置进行配置。

[plugin-docs]: https://swiftlang.github.io/swift-docc-plugin/documentation/swiftdoccplugin/generating-documentation-for-hosting-online/

#### 使用自定义路由托管文档归档

推荐使用文件服务器来托管文档。不过，如果你需要更好地控制服务器托管内容的方式，可以配置 Web 服务器的请求路由，使其用文档归档中的数据和资源来响应文档请求。

> Note: 以下几节以 Apache 为例。其他 Web 服务器也有类似的机制。有关进行类似配置的详细信息，请查阅你的服务器的文档。

要在网站上托管文档归档，请执行以下操作：

1. 将文档归档复制到 Web 服务器用来提供文件的目录中。在本例中，文档归档为 `MyNewPackage.doccarchive`。
2. 在服务器上添加一条规则，将以 `/documentation` 或 `/tutorial` 开头的传入 URL 重写为 `MyNewPackage.doccarchive/index.html`。
3. 为传入请求再添加一条规则，以支持文档归档中打包的资源，比如 CSS 文件和图片资源。

下面的示例 `.htaccess` 文件定义了适用于 Apache 的规则：

```shell
# Enable custom routing.
RewriteEngine On

# Route documentation and tutorial pages.
RewriteRule ^(documentation|tutorials)\/.*$ MyNewPackage.doccarchive/index.html [L]

# Route files and data for the documentation archive.
#
# If the file path doesn't exist in the website's root ...
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d

# ... route the request to that file path with the documentation archive.
RewriteRule .* MyNewPackage.doccarchive/$0 [L]
```

有了这些规则，Web 服务器就能提供对文档归档内容的访问。

配置好 Web 服务器来托管文档归档之后，可以使用持续集成工作流来使其保持最新：该工作流使用 `docc` 构建文档归档，并将生成的 `.doccarchive` 复制到 Web 服务器上。

<!-- Copyright (c) 2021-2023 Apple Inc and the Swift Project authors. All Rights Reserved. -->
