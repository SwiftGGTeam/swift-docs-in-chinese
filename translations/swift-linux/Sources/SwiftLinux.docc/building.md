# 构建 Swift 服务器应用程序

使用 Swift 包管理器构建你的服务器应用程序。

## 概述

使用 [Swift 包管理器](https://swift.swiftgg.team/documentation/package-manager/)来构建服务器应用程序。它为构建 Swift 代码提供了一个跨平台的基础。你可以使用命令行进行构建，也可以通过 Xcode 或 Visual Studio Code 等集成开发环境进行构建。

## 选择构建配置

Swift 包管理器支持两种不同的构建配置，每种配置都针对开发工作流的不同阶段进行了优化。这两种配置分别是 `debug` 和 `release`：前者用于日常开发，后者用于性能分析或生成生产环境的产物。

### 在开发期间使用调试构建

当你在不加额外参数的情况下运行 `swift build` 时，Swift 包管理器会创建一个调试构建：

```bash
swift build
```

调试构建包含完整的调试符号和运行时安全检查，这些在日常开发中必不可少。编译器会跳过大多数优化，以保持较快的编译速度并保留尽可能多的调试信息。这让你可以快速测试改动，并使用 `lldb` 和断点调试你的应用。然而，跳过优化可能会显著降低运行时性能。调试构建通常比对应的发布构建运行得更慢。

### 为生产环境创建发布构建

对于生产环境部署，请添加 `-c release` 参数来使用发布配置：

```bash
swift build -c release
```

发布配置会开启所有编译器优化。代价是编译时间更长，因为优化器要执行大量的分析和变换。发布构建仍然包含一些用于崩溃分析的调试信息，但会省略仅用于开发的检查和断言。

## 优化你的构建

除了选择调试模式或发布模式之外，还有一些编译器参数可以针对特定场景微调你的构建。

### 构建特定产品

如果你的包定义了多个可执行文件或库产品，Swift 包管理器默认会构建包中声明的所有内容。使用 `--product` 参数只构建你需要的内容：

```bash
swift build --product MyAPIServer
```

在单体仓库（monorepo）或包含多个部署目标的包中，构建特定产品非常有用。这样可以避免编译某次部署不需要的工具或测试辅助程序。

### 启用跨模块优化

Swift 支持跨模块优化，它让编译器可以跨越模块边界优化代码：

```bash
swift build -c release -Xswiftc -cross-module-optimization
```

`-Xswiftc` 参数会把选项传递给 Swift 编译器。`-cross-module-optimization` 告诉编译器跨模块边界进行优化。默认情况下，Swift 会孤立地优化每个模块。跨模块优化消除了这一边界，从而可以使用诸如在模块之间内联函数调用之类的技术。

对于频繁跨模块边界调用小函数的代码，这可以带来可观的性能提升。不过，由于优化取决于你的具体代码，效果因项目而异。在部署到生产环境之前，务必在开启和不开启该参数的情况下分别对你的实际工作负载进行基准测试。

### 为标准库选择静态链接或动态链接

默认情况下，Swift 构建产物会动态链接标准库。这样可以让单个构建产物更小，并且多个程序可以共享同一份 Swift 运行时。然而，动态链接要求部署目标上安装有 Swift 运行时。

如果在部署场景中你希望构建产物更加自包含，可以静态链接 Swift 标准库：

```bash
swift build -c release --static-swift-stdlib
```

这样生成的构建产物仍然会动态链接 `glibc`，但对目标系统的其他依赖更少。这些可执行文件直接内置了 Swift 运行时：

| 方面 | 动态链接 | 静态链接 |
|--------|----------------|----------------|
| 构建产物大小 | 较小（不包含运行时） | 较大（运行时包含在二进制文件中） |
| 部署复杂度 | 目标系统上需要有 Swift 运行时 | 自包含，不需要运行时 |
| 版本管理 | 必须与系统上的运行时版本匹配 | 每个产物都包含自己的运行时版本 |

当你部署到无法控制系统配置的虚拟机或裸机上时，静态链接可以消除对预装 Swift 运行时的依赖。

> Note: 这种技术不适用于 Apple 平台。

## 保留用于符号化的调试信息

发布构建针对性能进行了优化，默认不会嵌入 DWARF 调试信息。没有 DWARF 的话，崩溃的二进制文件的栈跟踪只会报告原始地址，而不是函数名、文件和行号。你有两种方式让符号化继续可用：把调试信息嵌入二进制文件中，或者把它拆分到一个单独发布的附属文件（sidecar file）中。

### 将调试信息拆分到附属文件中

为了让可部署的产物更小，可以把调试信息分离到单独的文件中，并剥离原始二进制文件中的调试信息。Linux 发行版的 `-debuginfo` 和 `-dbgsym` 包采用的就是这种布局。

```bash
cd .build/release

# Copy debug sections into a sidecar file.
objcopy --only-keep-debug MyServer MyServer.debug

# Remove debug information from the deployed binary.
objcopy --strip-debug --strip-unneeded MyServer

# Record a link from the stripped binary to its sidecar.
objcopy --add-gnu-debuglink=MyServer.debug MyServer
```

现在你有了两个产物：一个是经过剥离的小体积 `MyServer`，用于放入容器或发行版软件包中发布；另一个是 `MyServer.debug`，用于发布到符号服务器，或放在配套的调试信息包中发布。关于符号化工具在崩溃时如何使用附属文件，请参阅 <doc:debugging-a-service-using-a-backtrace#将栈帧映射到源代码>。

关于此类流程的更多示例，请查看 Swift GitHub 仓库中的[回溯脚本](https://github.com/swiftlang/swift/blob/main/test/Backtracing/Inputs/)。

### 验证构建 ID 是否匹配

只有当附属文件与它所描述的二进制文件具有相同的构建 ID 时，它才有用。链接器会把构建 ID 写入 `.note.gnu.build-id` 节，该节在剥离后依然保留，符号化工具就是用它来配对这两个文件的。

从每个文件中读取构建 ID：

```bash
readelf -n MyServer       | grep 'Build ID'
readelf -n MyServer.debug | grep 'Build ID'
```

当两个文件匹配时，这两条命令会打印出相同的十六进制值。如果不匹配，说明二进制文件和附属文件来自不同的构建；这种情况下，附属文件无法对该二进制文件进行符号化，你需要把二者一起重新构建。

## 为其他平台构建

Swift 构建产物既特定于平台，也特定于架构。在 macOS 上创建的产物只能在 macOS 上运行；在 Linux 上创建的产物只能在 Linux 上运行。当你在 macOS 上工作而要部署到 Linux 服务器时，这就带来了挑战。

你可以使用 Xcode 进行开发，但它无法生成用于部署的 Linux 产物。Swift 提供了两种主要的跨平台构建方式。

### 使用 Linux 容器构建

在 macOS 上，你可以使用 [Apple 的 container 工具](https://github.com/apple/container)或 Docker CLI 来验证你的项目能否在 Linux 下构建。Apple 在 [Docker Hub](https://hub.docker.com/_/swift) 上发布了官方的 Swift Docker 镜像，它们提供了完整的 Linux 构建环境。

使用最新的 Swift 发布版本镜像来构建你的应用程序：

```bash
# Build with container
container run -c 2 -m 8g --rm -it \
  -v "$PWD:/code" -w /code \
  swift:latest swift build

# Build with Docker
docker run --rm -it \
  -v "$PWD:/code" -w /code \
  swift:latest swift build
```

这些命令会把当前目录挂载为容器中的 `/code`，将其设为工作目录，并在 Linux 环境中运行 `swift build`。`swift:latest` 容器镜像提供了这一环境，而 `swift build` 会生成与 Linux 兼容的构建产物。

如果你使用的是 Apple 芯片，并且需要以 `x86_64` Linux 服务器为目标，就需要用 `--platform` 选项指定目标平台：

```bash
# Build with container
container run -c 2 -m 8g --rm -it \
  -v "$PWD:/code" -w /code \
  --platform linux/amd64 \
  -e QEMU_CPU=max \
  swift:latest swift build

# Build with Docker
docker run --rm -it \
  -v "$PWD:/code" -w /code \
  --platform linux/amd64 \
  -e QEMU_CPU=max \
  swift:latest swift build
```

`--platform` 参数会让容器在 QEMU 模拟下运行。`-e QEMU_CPU=max` 环境变量会在模拟环境中启用最大的 CPU 特性集，让你的代码能够使用模拟所支持的最广泛的指令集。

要把代码构建到容器中，通常需要使用一个容器声明——Dockerfile 或 Containerfile——它指定了组装存放构建产物的容器镜像所需的全部步骤。基于容器的构建很适合用在 CI/CD 流水线中，也适合用来验证代码能否在 Linux 上顺利构建。然而，Docker 容器构建可能比原生构建更慢，在 Apple 芯片上尤其如此，因为 `x86_64` 容器需要通过模拟运行。

关于打包应用程序或服务的更多信息，请参阅 <doc:packaging>。

### 使用 VS Code Dev Container 构建

Visual Studio Code 支持 Dev Container 功能，它让你可以在本地机器上运行的容器中打开、构建和调试项目。Dev Container 会在容器提供的 Linux 环境中构建你的代码。关于使用 Dev Container 的更多信息，请阅读 [Visual Studio Code Dev Containers](https://docs.swift.org/vscode/documentation/userdocs/remote-dev/)。

### 使用 Static Linux SDK 进行交叉编译

如果基于 Docker 的构建所带来的性能开销影响了你的工作流，Swift 5.9 及更高版本提供了 Static Linux SDK。你可以在 [Swift.org 的安装页面](https://swift.swiftgg.team/install/)上找到安装 Static Linux SDK 的链接；详细说明请参阅 [Static Linux SDK 入门](https://swift.swiftgg.team/documentation/articles/static-linux-getting-started.html)。该 SDK 可以直接从 macOS 交叉编译到 Linux，而无需使用容器：

```bash
# Build for x86_64 Linux
swift build -c release --swift-sdk x86_64-swift-linux-musl

# Build for ARM64 Linux
swift build -c release --swift-sdk aarch64-swift-linux-musl
```

这些 SDK 目标使用 musl libc（一个轻量级 C 库）而不是 glibc（GNU C 库），来生成静态链接的构建产物。生成的可执行文件对目标 Linux 系统的依赖极少，因此可以在各个 Linux 发行版之间高度移植。不过，生成的可执行文件通常比动态链接的同等文件更大。

交叉编译在 Mac 的原生架构上运行，无需模拟，因此比基于 Docker 的构建更快。代价是构建环境的保真度：你验证的是代码能够交叉编译到 Linux，而不是它能在真实的 Linux 系统上构建。交叉编译还会限制你只能使用 SDK 中提供的静态库；你的代码无法使用 `dlopen` 或类似机制来动态加载目标系统上可用的库。

对大多数项目来说，这个区别并不重要。不过，具有复杂 C 依赖的包在 Linux 上原生构建与交叉编译时，行为可能会有所不同。

## 找到你的构建产物

编译完成后，找到你的构建产物。Swift 包管理器会把它们放在因平台和架构而异的目录中：

```bash
# Show where debug build artifacts are located
swift build --show-bin-path

# Show where release build artifacts are located
swift build --show-bin-path -c release
```

Swift 包管理器会把构建产品写入暂存路径，该路径默认为 `.build`，但具体位置可能因平台或 Swift 编译器版本而异。在部署脚本中使用 `--show-bin-path` 参数来定位构建产品，而不要硬编码特定于平台的路径。

如果你不确定某个二进制文件面向哪个平台，可以使用 `file` 命令来检查它：

```
file .build/debug/MyServer
```

在搭载 Apple 芯片的 macOS 上进行调试构建的输出：

```
.build/debug/MyServer: Mach-O 64-bit executable arm64
```

在 Apple 芯片上的容器内、于 Linux 中进行调试构建的输出：

```
.build/debug/MyServer: ELF 64-bit LSB pie executable,
  ARM aarch64, version 1 (SYSV), dynamically linked,
  interpreter /lib/ld-linux-aarch64.so.1, for GNU/Linux 3.7.0,
  BuildID[sha1]=ec68ac934b11eb7364fce53c95c42f5b83c3cb8d,
  with debug_info, not stripped
```

在 macOS 上使用 container 工具并通过 `x86_64` 模拟进行调试构建的输出：

```
.build/debug/MyServer: ELF 64-bit LSB pie executable,
  x86-64, version 1 (SYSV), dynamically linked,
  interpreter /lib64/ld-linux-x86-64.so.2, for GNU/Linux 3.2.0,
  BuildID[sha1]=40357329617ac9629e934b94415ff4078681b45a,
  with debug_info, not stripped
```

使用 Static Linux SDK（`swift build --swift-sdk x86_64-swift-linux-musl`）进行调试构建的输出：

```
.build/debug/MyServer: ELF 64-bit LSB executable,
  x86-64, version 1 (SYSV), statically linked,
  BuildID[sha1]=04ae4f872265b1e0d85ff821fd26fc102993b9f2,
  with debug_info, not stripped
```
