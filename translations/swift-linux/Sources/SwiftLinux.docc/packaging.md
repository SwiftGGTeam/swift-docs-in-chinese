# 使用容器打包 Swift 服务

构建一个容器，其中包含你的 Swift 服务及其资源和依赖。

## 概述

在云端运行你的服务需要配置、依赖和资源。容器提供了一种标准方式，把你的服务连同它所需的一切打包在一起。你可以使用 [Docker](https://www.docker.com) 或 [Container](https://github.com/apple/container) 等工具构建容器镜像，然后把该镜像部署到虚拟机或云托管基础设施（例如 Kubernetes 集群）上。

容器镜像会把服务运行所需的一切打包成一个可移植的单一产物。镜像的文件系统包含：

- 你的服务编译后的可执行文件
- Linux 系统库和运行时依赖
- 服务所需的资源，例如配置文件或静态资产

镜像还声明了控制容器如何启动的运行时元数据：

- 要运行的默认命令
- 为传入的网络连接暴露的端口
- 用于配置服务的环境变量的默认值

容器镜像由一层层文件系统变更堆叠而成。每一层都是只读的，并在使用它的各个镜像之间共享，这使得镜像的存储和传输都很高效。当你运行一个镜像时，容器运行时会在顶部添加一个可写层，并以容器的形式启动你的服务：容器就是镜像在其自身隔离环境中的一个运行实例。

在运行时，你的部署环境可以把额外的文件系统（例如配置映射或密钥）挂载到容器中，以提供因环境而异的值。

### Swift 容器镜像

Swift 项目在 [Docker Hub](https://hub.docker.com/_/swift) 上发布了容器镜像，你可以用它们来构建和运行服务。这些镜像有两种形式：

- **完整 SDK 镜像**包含 Swift 编译器、标准库和开发工具。例如，`swift:6.2-noble` 提供了基于 Ubuntu 24.04 的 Swift 6.2。

- **精简运行时镜像**只在一个最小化的 Linux 发行版上包含 Swift 运行时库。在多阶段构建中把它们用作最后一个阶段，可以让部署的镜像保持较小。例如，`swift:6.2-noble-slim` 提供了一个带有 Swift 运行时的最小化 Ubuntu 24.04 镜像。

当你静态链接 Swift 标准库时，也可以使用普通的 Linux 发行版镜像（例如 `ubuntu:noble`）作为基础镜像。

> Tip: 把镜像固定到特定的 Swift 版本（例如 `swift:6.2-noble`），而不是使用 `latest` 标签。固定镜像版本可以让构建更加可复现，并避免在新的 Swift 版本发布时出现意外变化。

你的组织可能会提供经过审核的基础镜像，它们体现了组织的安全策略和运维最佳实践。如果有的话，请在这些基础镜像之上进行构建。

### 构建容器镜像

单阶段构建会在一个镜像中编译并打包你的服务。在项目根目录下创建一个名为 `Dockerfile` 的文件：

```Dockerfile
FROM swift:6.2-noble

WORKDIR /workspace
COPY . /workspace

RUN swift build -c release --static-swift-stdlib

EXPOSE 8080
CMD [".build/release/<executable-name>"]
```

`EXPOSE` 指令声明了你的服务监听的端口。它并不会发布该端口——发布端口需要在运行时通过 `-p` 完成——但它记录了预期的网络接口，并且一些编排器和工具会用到它。

构建镜像。`-t` 参数用名称和版本为镜像打上标签：

```bash
container build -t <my-app>:latest .
```

标签在本地用于标识镜像，并决定了镜像推送到注册中心时的去向。惯例是 `<name>:<version>`——例如 `my-app:1.0` 或 `my-app:latest`。选择一个与你的服务相符的名称，以及一个能反映本次构建的版本。如果你没有加上 `:` 和版本字符串，工具会默认使用 `:latest`。

> Note: 本指南中的示例使用的是 [Apple 的 container 工具](https://github.com/apple/container)提供的 `container` 命令。`docker` 命令接受相同的参数，用法也相同。

这种方式适用于快速的本地构建，但镜像中包含了完整的 Swift 编译器和开发工具，它们会增加数百兆字节的体积，而你的服务在运行时根本用不到，同时还会扩大所部署容器的攻击面。

### 使用多阶段构建精简镜像

[多阶段构建](https://docs.docker.com/build/building/multi-stage/)把编译与打包分离开来。第一阶段使用完整 SDK 镜像编译你的服务。第二阶段只把编译好的可执行文件复制到一个最小化的运行时镜像中，生成的最终镜像只有原来大小的一小部分。

```Dockerfile
# Stage 1: Build
FROM swift:6.2-noble AS builder

WORKDIR /workspace
COPY . /workspace

RUN swift build -c release --static-swift-stdlib

# Stage 2: Package
FROM ubuntu:noble
COPY --from=builder /workspace/.build/release/<executable-name> /

EXPOSE 8080
CMD ["/<executable-name>"]
```

`--static-swift-stdlib` 参数会把 Swift 标准库链接到你的可执行文件中，因此最终镜像不需要安装 Swift 运行时。如果你的服务使用了 `FoundationNetworking` 或 `FoundationXML`，请使用 `swift:6.2-noble-slim` 代替 `ubuntu:noble`，以获得较小的运行时镜像。这个镜像包含了这些框架所需的系统库：`libcurl` 和 `libxml2`。

用同样的方式构建并运行镜像：

```bash
container build -t <my-app>:latest .
```

> Tip: 在项目根目录下创建一个 `.dockerignore` 文件，把 `.build/` 和 `.git/` 等目录排除在构建上下文之外。如果没有这个文件，`COPY . /workspace` 会把所有内容都发送给构建守护进程，这会拖慢构建速度，还可能使镜像层变得臃肿。

### 在运行时镜像中包含回溯器

当 Swift 服务崩溃时，运行时会调用一个辅助程序二进制文件 `swift-backtrace` 来捕获栈跟踪，并将其写入 stderr。精简运行时镜像不包含这个辅助程序，因此崩溃会悄无声息地终止，不留下任何跟踪信息。工具链在构建器镜像中提供了一个静态链接的回溯器，你可以把它原样复制到运行时阶段：

```Dockerfile
COPY --from=builder /usr/libexec/swift/linux/swift-backtrace-static \
     /usr/bin/swift-backtrace
```

运行时会查找名为 `swift-backtrace` 的二进制文件，因此 COPY 在把这个静态辅助程序复制到 `/usr/bin` 时会对它进行重命名。

对于没有 TTY 的容器，请设置 `SWIFT_BACKTRACE`，让回溯器以非交互方式运行，并写出机器可读的输出：

```Dockerfile
ENV SWIFT_BACKTRACE=enable=yes,interactive=no
```

当前的 Swift 工具链在 Linux 服务器架构上的发布构建中会保留帧指针，因此一般的构建不需要额外的参数。快速栈展开器依赖帧指针；没有帧指针时，运行时会退而使用基于 DWARF 的栈展开，这种方式更慢，但只要存在 `.eh_frame` 信息，仍然可以生成完整的跟踪信息。

关于 `SWIFT_BACKTRACE` 的全部选项，请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。要使用捕获的跟踪信息调试服务，请参阅 <doc:debugging-a-service-using-a-backtrace>。

### 缓存构建产物以加快重新构建

上面的 Dockerfile 每次都会把所有源文件复制到镜像中并从头开始构建。对于小项目来说这没有问题，但随着服务的增长，每次改动都重新构建所有依赖会拖慢开发周期。

[Docker BuildKit 缓存挂载](https://docs.docker.com/build/cache/)可以在多次构建之间持久保留目录。Swift 包管理器解析好的包和编译好的产物可以在多次调用之间保留下来。绑定挂载只传入每个步骤所需的文件，而不会把它们复制到镜像层中，这样即使源文件发生变化，缓存也能保持有效。

下面的 Dockerfile 在不同的步骤中分别解析依赖和进行构建，每个步骤都为构建目录使用缓存挂载：

```Dockerfile
# Stage 1: Build
FROM swift:6.2-noble AS builder

WORKDIR /workspace

# Resolve dependencies — re-runs only when Package.swift or Package.resolved change
RUN --mount=type=cache,target=/tmp/.build,sharing=locked \
    --mount=type=bind,source=Package.swift,target=Package.swift \
    --mount=type=bind,source=Package.resolved,target=Package.resolved \
    swift package resolve --force-resolved-versions --build-path /tmp/.build

# Build the executable — reuses cached dependencies and prior compilation results
RUN --mount=type=cache,target=/tmp/.build,sharing=locked \
    --mount=type=bind,source=Package.swift,target=Package.swift \
    --mount=type=bind,source=Package.resolved,target=Package.resolved \
    --mount=type=bind,source=./Sources,target=./Sources \
    swift build -c release --static-swift-stdlib \
      --product <executable-name> --build-path /tmp/.build && \
    cp /tmp/.build/release/<executable-name> /usr/local/bin/

# Stage 2: Package
FROM ubuntu:noble
COPY --from=builder /usr/local/bin/<executable-name> /

EXPOSE 8080
CMD ["/<executable-name>"]
```

缓存挂载（`--mount=type=cache`）会在多次构建之间保留 `/tmp/.build` 目录。Swift 包管理器会复用先前解析好的包和编译好的模块。绑定挂载（`--mount=type=bind`）把特定文件传入每个 `RUN` 步骤，而不会将它们添加到镜像层中。对源文件的修改不会使缓存失效。

由于缓存挂载不属于最终的镜像层，构建步骤会在第二阶段取用编译好的二进制文件之前，显式地把它复制到一个已知路径。

> Note: 如果你的项目包含 `Snippets/` 目录或 `Package.swift` 引用的其他非源代码目录，请在构建步骤中为这些目录添加额外的绑定挂载。

### 为不同的平台构建

如果你的开发机和部署目标使用不同的 CPU 架构——例如在 Apple 芯片（arm64）上构建，而部署到 x86_64 云基础设施——那么在构建镜像时需要指定目标平台。

使用 `docker` 时，请使用 `--platform` 参数：

```bash
docker build --platform linux/amd64 -t <my-app>:latest .
```

要在一条命令中为多个架构构建，请使用 `docker buildx`，它会生成一个多架构镜像清单：

```bash
docker buildx build --platform linux/amd64,linux/arm64 -t <my-app>:latest .
```

关于设置细节，包括如何创建支持跨平台模拟的构建器，请参阅 [Docker 的多平台构建文档](https://docs.docker.com/build/building/multi-platform/)。

Apple 的 `container` 工具默认为宿主机架构构建。要以不同的架构为目标，请使用 `--arch` 参数：

```bash
container build --arch amd64 -t <my-app>:latest .
```

> Note: 跨平台构建使用模拟，这比原生构建慢得多。如果可能，请在与部署架构相匹配的基础设施上构建，例如为 x86_64 部署使用 x86_64 的 CI 运行器。

### 推送到注册中心

容器注册中心负责存储和分发镜像，以便其他系统可以拉取并运行它们。要推送镜像，先用注册中心的主机名和仓库路径为其打上标签，然后推送打好标签的镜像。

以 [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry) 为例：

```bash
container tag <my-app>:latest ghcr.io/<github-username>/<my-app>:latest
container push ghcr.io/<github-username>/<my-app>:latest
```

推送需要在注册中心进行身份验证。关于如何从命令行登录，请参阅 [Docker 的注册中心身份验证文档](https://docs.docker.com/reference/cli/docker/login/)。

> Tip: 如果你使用的是 `container` 而不是 `docker`，请使用 `container registry login` 进行身份验证。

你也可以在构建时直接应用完整的注册中心标签：

```bash
container build -t ghcr.io/<github-username>/<my-app>:1.0 .
container push ghcr.io/<github-username>/<my-app>:1.0
```

> Note: 你的组织或云托管服务商可能运营着自己的容器注册中心。请向你的团队确认正确的注册中心主机名和身份验证方式。

### 在本地运行以进行验证和调试

从你的镜像运行一个容器，验证它能否正确启动：

```bash
container run <my-app>:latest
```

要把容器中的端口暴露给宿主机，请使用 `-p` 参数。第一个数字是宿主机端口，第二个是容器端口：

```bash
container run -p 8080:8080 <my-app>:latest
```

使用 `-e` 传入环境变量，无需重新构建即可配置你的服务：

```bash
container run -p 8080:8080 -e LOG_LEVEL=debug <my-app>:latest
```

使用 `-v` 把本地目录挂载到容器中，以提供配置文件，或者检查服务写入磁盘的输出：

```bash
container run -v "$PWD/config:/config" <my-app>:latest
```

进行交互式调试时，可以把 `--rm` 和 `-it` 结合使用。`--rm` 参数会在容器退出时将其删除，这样已停止的容器就不会越积越多。`-it` 参数会附加一个交互式终端。你可以用 Control-C 中断进程，也可以覆盖默认命令来探索容器的文件系统：

```bash
container run --rm -it <my-app>:latest /bin/sh
```

这会让你进入容器内的一个 shell。你可以检查文件系统，确认文件位于预期的位置，并验证运行时环境。
