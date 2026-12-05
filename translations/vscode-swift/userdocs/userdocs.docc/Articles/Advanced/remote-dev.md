# Visual Studio Code 开发容器

使用容器创建可复用的开发环境。

## 概述

[VS Code 开发容器（Dev Containers）](https://code.visualstudio.com/docs/remote/containers)让你可以在容器中运行代码和环境。对于在 macOS 上开发、部署到 Linux 的 Swift 开发者来说，这尤其有用。你可以借此确保代码运行时在 Foundation 中不存在兼容性问题。本扩展还可以与 [GitHub Codespaces](https://github.com/features/codespaces) 配合使用，让你在网页上编写代码。

## 要求

除了安装 Swift 扩展之外，你还必须在机器上安装 Docker，用来运行开发容器。更多细节请参阅 [Visual Studio Code 文档](https://code.visualstudio.com/docs/devcontainers/containers)。

接下来，安装 [Remote Development 扩展包](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.vscode-remote-extensionpack)，它包含了在 VS Code 中使用远程环境所需的扩展。如果你只想使用开发容器（而不使用 SSH 或 WSL 容器），也可以只安装 [Dev Containers 扩展](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)。

## 在容器中运行

### 手动设置

VS Code 需要一个 `.devcontainer` 目录，其中的 `devcontainer.json` 定义了各项设置，还可以选择性地包含一个 `Dockerfile`，用于定义运行所用的容器。

首先创建该目录。然后创建 `devcontainer.json` 并写入以下内容：

```json
{
    "name": "Swift 5.5",
    "image": "swift:5.5",
    "extensions": [
      "swiftlang.swift-vscode"
    ],
    "settings": {
      "lldb.library": "/usr/lib/liblldb.so"
    },
    "forwardPorts": [8080]
}
```

这定义了在开发容器中运行 Swift 包所需的最少设置。各项的作用如下：

* `name`：用于指定开发容器的名称。
* `image`：要运行的 Docker 容器镜像。你可以选择任意版本的 Swift，包括 [nightly 版本](https://hub.docker.com/r/swiftlang/swift)。
* `extensions`：要在开发环境中安装的扩展。你不需要指定扩展的依赖，例如 LLDB。
* `settings`：覆盖扩展的任意设置。上面的示例设置了 LLDB 路径，以免 Swift 扩展尝试自行设置它。
* `forwardPorts`：要启用转发的端口。例如，如果你在构建 Swift 服务器应用，可能就需要包含这一项。

这就是让开发容器运行起来所需的全部内容！

#### 使用自定义 Dockerfile

你可能希望使用纳入版本控制的自定义 Docker 容器，以便为你的团队轻松搭建开发环境。在 `devcontainer.json` 中，把 `image` 替换为以下内容：

```json
{
    "build": { "dockerfile": "Dockerfile" },
    // ...
}
```

这样会使用 `.devcontainer` 中提供的 `Dockerfile`。创建该文件并写入你自定义的 Dockerfile。例如：

```docker
FROM swift:5.5
```

### 使用自定义 Docker Compose 文件

对于更复杂的开发环境，你可能需要使用 Docker Compose。如果要使用 Docker Compose，`devcontainer.json` 文件中需要包含三项设置：
- `dockerComposeFile`：你的 docker compose 文件
- `service`：你要运行的服务
- `workspaceFolder`：项目的根文件夹

你的 `devcontainer.json` 应该类似这样

```json
{
    "name": "MyService: 5.6-focal",
    "dockerComposeFile": "docker-compose.yml",
    "service": "app",
    "workspaceFolder": "/workspace",
    "extensions": [
      "swiftlang.swift-vscode",
    ],
    "settings": {
      "lldb.library": "/usr/lib/liblldb.so"
    },
}
```

下面是一个会启动 redis 服务器的 `docker-compose.yml` 文件示例

```yaml
version: "3.3"

services:
  app:
    image: swift:5.6-focal
    volumes:
      - ..:/workspace
    depends_on:
      - redis
    environment:
      - REDIS_HOST=redis
    command: sleep infinity

  redis:
    image: redis
    ports:
      - "6379:6379"
```

注意，`devcontainer.json` 中的 `service` 和 `workspace` 变量引用了 `docker-compose.yml` 中的 `app` 服务和工作区卷。在你使用开发容器的整个过程中，`app` 服务都必须保持运行。这里我们通过使用 `sleep infinity` 命令来做到这一点。它依赖于 `redis` 服务，在代码中可以使用服务名 `redis` 来引用该服务。我还加入了一个 `REDIS_HOST` 环境变量，可以在你的代码中使用。

### 自动设置

VS Code 可以自动为你的项目配置开发容器。在命令面板（`F1`）中选择 **Dev Containers: Add Development Container Configuration Files...**，然后选择 Swift。

### 在容器中运行

设置好 `.devcontainer` 后，在命令面板中运行 **Dev Containers: Reopen in Container**。VS Code 会重新启动，并在你的开发容器中运行！

关于在开发容器中运行项目的更多细节以及可用的配置选项，请参阅 [Visual Studio Code 文档](https://code.visualstudio.com/docs/remote/remote-overview)。
