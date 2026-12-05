# swift sdk install

@Metadata {
    @PageImage(purpose: icon, source: command-icon)
    @Available("Swift", introduced: "6.1")
}

将指定的 Swift SDK bundle 安装到 SwiftPM 可以发现的位置。

## 概述

如果该 artifact bundle 位于远程位置，会先将其下载到本地文件系统。

```
sdk install [--package-path=<package-path>]
  [--cache-path=<cache-path>] [--config-path=<config-path>]
  [--security-path=<security-path>]
  [--scratch-path=<scratch-path>]
  [--swift-sdks-path=<swift-sdks-path>]
  [--toolset=<toolset>...]
  [--pkg-config-path=<pkg-config-path>...]
  <bundle-path-or-url> [--checksum=<checksum>]
  [--color-diagnostics] [--no-color-diagnostics] [--version]
  [--help]
```

- term **--package-path=\<package-path\>**:

*指定要操作的包路径（默认为当前目录）。这会在执行任何其他操作之前更改工作目录。*


- term **--cache-path=\<cache-path\>**:

*指定共享缓存目录的路径。*


- term **--config-path=\<config-path\>**:

*指定共享配置目录的路径。*


- term **--security-path=\<security-path\>**:

*指定共享安全目录的路径。*


- term **--scratch-path=\<scratch-path\>**:

*指定自定义的暂存目录路径。（默认为 .build）*


- term **--swift-sdks-path=\<swift-sdks-path\>**:

*包含已安装 Swift SDK 的目录路径。*


- term **--toolset=\<toolset\>**:

*指定为目标平台构建时使用的工具集 JSON 文件。多次使用该选项可以指定多个工具集。这些工具集会按照指定的顺序合并为当前构建所用的单个最终工具集。*


- term **--pkg-config-path=\<pkg-config-path\>**:

*指定搜索 pkg-config `.pc` 文件的备用路径。多次使用该选项可以指定多个路径。*


- term **bundle-path-or-url**:

*要安装的 Swift SDK bundle 的本地文件系统路径或 URL。*


- term **--checksum=\<checksum\>**:

*使用 `swift package compute-checksum` 生成的 bundle 校验和。*


- term **--color-diagnostics|no-color-diagnostics**:

*在输出到 TTY 时启用或禁用彩色诊断信息。默认情况下，连接到 TTY 时启用彩色诊断信息，否则禁用。*


- term **--version**:

*显示版本。*


- term **--help**:

*显示帮助信息。*

