# swiftly 入门

开始使用 swiftly 和 Swift。

## 概述

要开始使用 swiftly，你可以从 [swift.org](https://swift.org/download) 下载它，然后解压安装包。

@TabNavigator {
    @Tab("Linux") {
        如果你使用的是 Linux，可以下载二进制文件：

        ```
        curl -L https://download.swift.org/swiftly/linux/swiftly-$(uname -m).tar.gz > swiftly.tar.gz
        tar zxf swiftly.tar.gz
        ```

        然后运行 swiftly init 完成安装：

        ```
        ./swiftly init
        ```
    }

    @Tab("macOS") {
        在 macOS 上，你可以像下面这样在命令行中运行 pkg 安装程序，也可以双击安装包来运行它（不推荐）：

        ```
        curl -L https://download.swift.org/swiftly/darwin/swiftly.pkg > swiftly.pkg
        installer -pkg swiftly.pkg -target CurrentUserHomeDirectory
        ```

        安装包安装完成后，运行 `swiftly init` 完成安装：

        ```
        ~/.swiftly/bin/swiftly init
        ```
    }
}

Swiftly 会安装自身，并下载最新可用的 Swift 工具链。请按照提示完成可能需要的其他步骤。一切就绪后，你就可以开始使用 Swift 了。

```
$ swift --version

Swift version 6.0.3 (swift-6.0.3-RELEASE)
...

$ swift build        # Build with the latest (6.0.3) toolchain
```

你可以安装（并使用）另一个发布版本工具链：

```
$ swiftly install --use 5.10

$ swift --version

Swift version 5.10.1 (swift-5.10.1-RELEASE)
...

$ swift build    # Build with the 5.10.1 toolchain
```

使用最新的每日快照快速测试你的包，为下一个版本做好准备：

```
$ swiftly install main-snapshot
$ swiftly run swift test +main-snapshot   # Run "swift test" with the main-snapshot toolchain
$ swift build                             # Continue to build with my usual toolchain
```

用完这个工具链后，将它卸载：

```
$ swiftly uninstall main-snapshot
```

## 通过 HTTP 代理安装工具链

Swiftly 从 https://swift.swiftgg.team/ 下载工具链列表，并通过 https://download.swift.org 从 CDN 获取工具链。如果你的环境需要使用代理，Swiftly 会尝试使用标准环境变量 `http_proxy`、`HTTP_PROXY`、`https_proxy` 或 `HTTPS_PROXY` 来确定要使用的代理服务器，而不是直接建立连接。

使用代理下载最新的每日快照：
```
$ export https_proxy=http://proxy:3128
$ swiftly install main-snapshot
```

## See Also

- <doc:shell-autocompletion>
- <doc:install-toolchains>
- <doc:use-toolchains>
- <doc:uninstall-toolchains>
- <doc:swiftly-cli-reference>

