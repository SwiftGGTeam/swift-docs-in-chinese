# 以静态二进制文件部署 Swift 服务

构建完全自包含的 Swift 可执行文件，并将其部署到最小化容器中或直接部署到 Linux 机器上。

## 概述

Static Linux SDK 生成的 Swift 可执行文件没有任何外部依赖——连 C 库都不需要。这让你可以在任何 Linux 机器上运行该二进制文件，而无论其发行版是什么，从而带来了动态链接构建无法实现的部署选择。

你可以把二进制文件复制到 `scratch` 或 distroless 容器镜像中，镜像里除了你的可执行文件之外什么都没有。也可以完全不用容器，直接把二进制文件复制到虚拟机上。无论采用哪种方式，得到的都是体积尽可能小、攻击面也尽可能小的部署产物。

本文将带你完成安装 SDK、构建静态二进制文件以及部署它的全过程。

### 安装 Static Linux SDK

Static Linux SDK 需要开源的 Swift 工具链。Xcode 自带的工具链不支持基于 SDK 的交叉编译。使用 `swiftly` 安装开源的 Swift 工具链，然后为该工具链安装 Static Linux SDK。前往 [swift.org](https://swift.swiftgg.team/install/) 获取安装这两者的链接和命令。

使用 `swift sdk install` 安装 SDK，并提供与你的 Swift 版本对应的 URL。该命令的形式如下：

```bash
swift sdk install <url> --checksum <checksum>
```

安装完成后，验证 SDK 是否可用：

```bash
swift sdk list
```

输出中包含 `x86_64-swift-linux-musl` 和 `aarch64-swift-linux-musl` 之类的 SDK 名称，你会在构建命令中用到它们。

### 构建静态二进制文件

使用 `--swift-sdk` 参数构建你的服务，并指定目标架构：

```bash
swift build -c release --swift-sdk aarch64-swift-linux-musl
```

对于 x86_64 目标，使用对应的 SDK 名称：

```bash
swift build -c release --swift-sdk x86_64-swift-linux-musl
```

这会在 `.build/release/` 中生成一个静态链接的 ELF 二进制文件，你可以把它复制到任何 Linux 系统上直接运行。该 SDK 使用 [Musl](https://musl.libc.org) 代替 Glibc，并静态链接了可执行文件所需的一切——包括 Swift 标准库、Foundation，以及 libcurl 和 libxml2 等系统库。

> Note: 由于 Musl 取代了 Glibc，一些导入 C 库的包需要做出修改——例如把导入语句从 `Glibc` 改为 `Musl`。Swift 标准库和 Foundation 会自动处理这一点。

### 部署到 distroless 容器镜像

distroless 容器镜像不包含任何操作系统工具——没有包管理器，没有 shell，除了你放进去的东西之外什么都没有。这消除了一整类潜在的漏洞，因为镜像中没有可供攻击者利用的多余程序。

由于 Static Linux SDK 是在你的开发机上进行交叉编译的，你不需要使用带有 Swift SDK 构建器镜像的多阶段 Dockerfile。在本地构建二进制文件，然后使用一个最小化的 `Dockerfile`，把预先构建好的可执行文件复制到 `scratch` 镜像——一个完全空白的基础镜像——中：

```bash
swift build -c release --swift-sdk aarch64-swift-linux-musl
```

```Dockerfile
FROM scratch
COPY .build/release/<executable-name> /

EXPOSE 8080
ENTRYPOINT ["/<executable-name>"]
```

最终的镜像只包含一个文件：你的可执行文件。

如果你的服务需要发起出站 TLS 连接，镜像中还需要 CA 证书。在构建时从任意 Linux 镜像中复制它们：

```Dockerfile
FROM ubuntu:noble AS certs
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates

FROM scratch
COPY --from=certs /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY .build/release/<executable-name> /

EXPOSE 8080
ENTRYPOINT ["/<executable-name>"]
```

构建容器镜像：

```bash
container build -t <my-app>:latest .
```

> Note: 基于 `scratch` 的镜像不包含 shell，因此你无法使用 `container run --rm -it <my-app> /bin/sh` 进行调试。如果你需要 shell 来排查问题，请在开发期间使用精简的基础镜像，在生产环境中再切换到 `scratch`。

### 包含 swift-backtrace 以进行崩溃诊断

`scratch` 容器中的静态二进制文件没有可供运行时回退使用的工具链目录布局。因此，运行时用来查找 `swift-backtrace` 的默认路径在镜像中并不存在。要在崩溃时获得回溯信息，请从 Swift 容器镜像中把静态辅助程序复制到你的最终镜像中，并显式地把它的路径传递给运行时：

```Dockerfile
FROM swift:6.2-noble AS toolchain

FROM scratch
COPY --from=toolchain /usr/libexec/swift/linux/swift-backtrace-static /swift-backtrace
COPY .build/release/<executable-name> /

ENV SWIFT_BACKTRACE=enable=yes,interactive=no,symbolicate=off,swift-backtrace=/swift-backtrace

EXPOSE 8080
ENTRYPOINT ["/<executable-name>"]
```

`swift-backtrace=/swift-backtrace` 设置会覆盖运行时的默认查找方式，并将其指向正确的位置。`symbolicate=off` 设置可以让崩溃处理保持快速；之后你再针对原始二进制文件解析地址。

关于 `SWIFT_BACKTRACE` 的全部选项，请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。要使用捕获的跟踪信息调试服务，请参阅 <doc:debugging-a-service-using-a-backtrace>。

### 使用 Swift Container Plugin 构建和发布

[Swift Container Plugin](https://github.com/apple/swift-container-plugin) 把构建、打包和推送到注册中心合并成了一条命令。它使用 Static Linux SDK 构建你的服务，把可执行文件打包到容器镜像中，并把镜像发布到容器注册中心——整个过程无需 Dockerfile。

把该插件添加到你的 `Package.swift` 中：

```swift
dependencies: [
    .package(url: "https://github.com/apple/swift-container-plugin", from: "0.1.0"),
],
```

然后构建并发布：

```bash
swift package --swift-sdk aarch64-swift-linux-musl \
    build-container-image --repository registry.example.com/my-app
```

该插件生成的最小化镜像与基于 `scratch` 的 Dockerfile 生成的镜像相当，并会把它推送到指定的注册中心。使用任意容器运行时运行发布的镜像：

```bash
container run -p 8080:8080 registry.example.com/my-app
```

> Tip: 在 CI 流水线中，如果你希望用一条可重复执行的命令生成可直接部署的镜像，容器插件尤其有用。

### 直接部署到 Linux 机器

静态二进制文件可以在任何 Linux 机器上运行，因此你可以把它直接复制到虚拟机或裸机服务器上：

```bash
scp .build/release/<executable-name> user@server:/usr/local/bin/
```

在服务器上直接运行该可执行文件：

```bash
ssh user@server /usr/local/bin/<executable-name>
```

使用你偏好的配置管理工具（例如 Ansible、Chef、Puppet 或 shell 脚本）在多台主机之间自动化部署。
