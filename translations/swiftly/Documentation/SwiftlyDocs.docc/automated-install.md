# 自动安装 swiftly

自动安装 swiftly 和 Swift 工具链。

## 概述

本指南帮助你将 swiftly 和工具链的安装过程自动化，使其能够在无人值守的情况下运行，例如在构建系统或持续集成系统中。本指南假定你对自己的构建系统已有一定的了解。示例基于典型的 Unix 环境。

### 下载二进制文件

首先，从 swift.org 下载适用于你的操作系统（例如 Linux）和处理器架构（例如 `arm64` 或 `x86_64`）的 swiftly 二进制文件。下面是使用常见的 curl 命令的示例。

```
curl -L https://download.swift.org/swiftly/linux/swiftly-$(uname -m).tar.gz > swiftly.tar.gz
tar zxf swiftly.tar.gz
```

在 macOS 上，像下面这样在命令行中下载 pkg 文件并解压：

```
curl -L https://download.swift.org/swiftly/darwin/swiftly.pkg > swiftly.pkg
installer -pkg swiftly.pkg -target CurrentUserHomeDirectory
```

> Tip: 如果你使用的是 Linux，则需要 GPG 和「ca-certificates」包，它们提供根证书颁发机构的证书，用于建立 swiftly 发起所需 API 请求时所需的信任。在终端用户环境中，这个包通常已经预装，但在更精简的安装中可能并不存在。

### 安装 swiftly

下载 swiftly 之后，运行 `init` 子命令完成安装。下面的示例命令会打印详细输出，对所有提示都假定回答「是」，并跳过自动安装最新的 Swift 工具链：

```
./swiftly init --verbose --assume-yes --skip-install    # the swiftly binary is extracted to ~/local/bin/swiftly on macOS
```

Swiftly 已经安装完毕，但当前 shell 可能还没有更新为新的环境变量，例如 `PATH`。`init` 命令会打印说明，告诉你如何在不打开新 shell 的情况下更新当前 shell 环境。下面的输出是 Linux 上的示例，对于其他操作系统、用户名或 shell，具体内容可能有所不同：

```
To begin using installed swiftly from your current shell, first run the following command:

. "/root/.local/share/swiftly/env.sh"
```

> Note: 在 macOS 上，安装 swiftly 和工具链时，请运行 'hash -r' 来重新计算 zsh 的 PATH 缓存。

你可以把这条命令加入构建脚本的命令列表中，这样构建过程就能接着从 PATH 中调用 swiftly。

### 安装工具链

通常，下一步是使用带有 `--post-install-file` 选项的 `install` 命令安装特定的 Swift 工具链：

```
swiftly install 5.10.1 --post-install-file=post-install.sh
```

系统可能需要执行一些安装后步骤，才能做好使用该 Swift 工具链的准备。如果使用工具链需要额外的安装后步骤，这些步骤会被写入你指定的文件，即上例中的 `post-install.sh`。你可以检查该文件是否存在，并运行它来完成这些最后的步骤。如果构建以 root 用户身份运行，你可以在典型的 Unix shell 中像这样检查并运行它：

```
if [ -f post-install.sh ]; then
    . post-install.sh
fi
```

> Note: 如果系统以普通用户身份运行你的脚本，那么你需要考虑到这一点：要么预先安装该工具链的系统依赖，要么以管理员用户身份、以安全的方式运行 `post-install.sh` 脚本。

### 自定义安装

如果你想将 swiftly 或它所管理的二进制文件安装到不同的位置，可以在运行 `swiftly init` 之前通过环境变量进行自定义。

- term `SWIFTLY_HOME_DIR`：swiftly 配置文件和环境脚本的位置
- term `SWIFTLY_BIN_DIR`：swiftly 二进制文件和工具链符号链接（例如 swift、swiftc 等）的位置
- term `TMPDIR`：swiftly 用来存放大文件（例如下载内容）的临时目录，这些文件会在之后被清理。

有时 swiftly 无法自动检测系统平台，或者该平台不受 Swift 支持。你可以将平台作为选项提供给 `swiftly init` 子命令：

```
swiftly init --platform=<platform_name>
```

还有其他可自定义的选项，例如覆盖安装（overwrite）。关于可用选项的更多细节，请查看帮助信息：

```
swiftly init --help
```

总之，swiftly 可以在构建系统和 CI 类系统上以无人值守的方式完成自身安装并安装工具链。本指南概述了编写该过程脚本的方法，并涵盖了一些可供你使用的不同选项。
