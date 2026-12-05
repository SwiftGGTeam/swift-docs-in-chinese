# swift package-collection describe

@Metadata {
    @PageImage(purpose: icon, source: command-icon)
    @Available("Swift", introduced: "5.5")
}

获取某个集合或已导入集合中某个包的元数据。

## 概述

此子命令显示某个集合或已导入集合中某个包的元数据。可以使用 `--json` 以 JSON 格式返回结果，以便集成到其他工具中。

### 集合的元数据和包

`describe` 既可用于之前已添加到用户所配置集合列表中的集合，也可用于预览任何其他集合。

```bash
$ swift package-collection describe [--json] https://www.example.com/packages.json
Name: Sample Package Collection
Source: https://www.example.com/packages.json
Description: ...
Keywords: best, packages
Created At: 2020-05-30 12:33
Packages:
    https://github.com/jpsim/yams
    ...
```

#### 已签名的包集合

如果集合已签名，SwiftPM 会在显示预览之前检查其签名是否有效。

```bash
$ swift package-collection describe https://www.example.com/bad-packages.json
The collection's signature is invalid. If you would like to continue please rerun command with '--skip-signature-check'.
```

用户可以忽略该错误继续预览集合，也可以通过传入 `--skip-signature-check` 标志预先跳过对包集合的签名检查：

```bash
$ swift package-collection describe https://www.example.com/packages.json --skip-signature-check
```

### 包的元数据

`describe` 还可以显示已导入集合中某个包的元数据：

```bash
$ swift package-collection describe [--json] https://github.com/jpsim/yams
Description: A sweet and swifty YAML parser built on LibYAML.
Available Versions: 4.0.0, 3.0.0, ...
Stars: 14
Readme: https://github.com/jpsim/Yams/blob/main/README.md
Authors: @norio-nomura, @jpsim
--------------------------------------------------------------
Latest Version: 4.0.0
Package Name: Yams
Modules: Yams, CYaml
Supported Platforms: iOS, macOS, Linux, tvOS, watchOS
Supported Swift Versions: 5.3, 5.2, 5.1, 5.0
License: MIT
```

### 包版本的元数据

用户可以通过传入 `--version` 查看某个包版本的更多元数据：

```bash
$ swift package-collection describe [--json] --version 4.0.0 https://github.com/jpsim/yams
Package Name: Yams
Version: 4.0.0
Modules: Yams, CYaml
Supported Platforms: iOS, macOS, Linux, tvOS, watchOS
Supported Swift Versions: 5.3, 5.2, 5.1, 5.0
License: MIT
```

## 用法

```
package-collection describe [--json] <package-url>
  [--version=<version>] [--skip-signature-check]
  [--package-path=<package-path>] [--cache-path=<cache-path>]
  [--config-path=<config-path>]
  [--security-path=<security-path>]
  [--scratch-path=<scratch-path>]
  [--swift-sdks-path=<swift-sdks-path>]
  [--toolset=<toolset>...]
  [--pkg-config-path=<pkg-config-path>...]
  [--enable-dependency-cache] [--disable-dependency-cache]
  [--enable-build-manifest-caching]
  [--disable-build-manifest-caching]
  [--manifest-cache=<manifest-cache>]
  [--enable-experimental-prebuilts]
  [--disable-experimental-prebuilts] [--verbose]
  [--very-verbose|vv] [--quiet] [--color-diagnostics]
  [--no-color-diagnostics] [--disable-sandbox] [--netrc]
  [--enable-netrc] [--disable-netrc]
  [--netrc-file=<netrc-file>] [--enable-keychain]
  [--disable-keychain]
  [--resolver-fingerprint-checking=<resolver-fingerprint-checking>]
  [--resolver-signing-entity-checking=<resolver-signing-entity-checking>]
  [--enable-signature-validation]
  [--disable-signature-validation] [--enable-prefetching]
  [--disable-prefetching]
  [--force-resolved-versions|disable-automatic-resolution|only-use-versions-from-resolved-file]
  [--skip-update] [--disable-scm-to-registry-transformation]
  [--use-registry-identity-for-scm]
  [--replace-scm-with-registry]
  [--default-registry-url=<default-registry-url>]
  [--configuration=<configuration>] [--=<Xcc>...]
  [--=<Xswiftc>...] [--=<Xlinker>...] [--=<Xcxx>...]
  [--triple=<triple>] [--sdk=<sdk>] [--toolchain=<toolchain>]
  [--swift-sdk=<swift-sdk>] [--sanitize=<sanitize>...]
  [--auto-index-store] [--enable-index-store]
  [--disable-index-store]
  [--enable-parseable-module-interfaces] [--jobs=<jobs>]
  [--use-integrated-swift-driver]
  [--explicit-target-dependency-import-check=<explicit-target-dependency-import-check>]
  [--build-system=<build-system>] [--=<debug-info-format>]
  [--enable-dead-strip] [--disable-dead-strip]
  [--disable-local-rpath] [--version] [--help]
```

- term **--json**:

*以 JSON 格式输出*


- term **package-url**:

*要获取信息的包或集合的 URL。*


- term **--version=\<version\>**:

*要获取信息的包的版本。*


- term **--skip-signature-check**:

*如果集合已签名，则跳过签名检查。*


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


- term **--enable-dependency-cache|disable-dependency-cache**:

*获取依赖时使用共享缓存。*


- term **--enable-build-manifest-caching|disable-build-manifest-caching**:


- term **--manifest-cache=\<manifest-cache\>**:

*Package.swift 清单的缓存模式。有效值为：（shared：共享缓存；local：包的构建目录；none：禁用）*


- term **--enable-experimental-prebuilts|disable-experimental-prebuilts**:

*是否为宏使用预构建的 swift-syntax 库。*


- term **--verbose**:

*提高输出的详细程度，包含信息性输出。*


- term **--very-verbose|vv**:

*提高输出的详细程度，包含调试输出。*


- term **--quiet**:

*降低输出的详细程度，仅包含错误输出。*


- term **--color-diagnostics|no-color-diagnostics**:

*在输出到 TTY 时启用或禁用彩色诊断信息。默认情况下，连接到 TTY 时启用彩色诊断信息，否则禁用。*


- term **--disable-sandbox**:

*执行子进程时不使用沙盒。*


- term **--netrc**:

*即使在优先使用其他凭据存储的情况下，也使用 netrc 文件。*


- term **--enable-netrc|disable-netrc**:

*从 netrc 文件加载凭据。*


- term **--netrc-file=\<netrc-file\>**:

*指定 netrc 文件路径。*


- term **--enable-keychain|disable-keychain**:

*在 macOS 钥匙串中搜索凭据。*


- term **--resolver-fingerprint-checking=\<resolver-fingerprint-checking\>**:


- term **--resolver-signing-entity-checking=\<resolver-signing-entity-checking\>**:


- term **--enable-signature-validation|disable-signature-validation**:

*验证从注册中心下载的已签名包版本的签名。*


- term **--enable-prefetching|disable-prefetching**:


- term **--force-resolved-versions|disable-automatic-resolution|only-use-versions-from-resolved-file**:

*仅使用 Package.resolved 文件中的版本；如果该文件已过期，则解析失败。*


- term **--skip-update**:

*在解析期间跳过从远程仓库更新依赖。*


- term **--disable-scm-to-registry-transformation**:

*禁用从源代码控制到注册中心的转换。*


- term **--use-registry-identity-for-scm**:

*在包注册中心中查找源代码控制依赖，并尽可能使用它们在注册中心中的标识，以帮助在这两种来源之间去重。*


- term **--replace-scm-with-registry**:

*在注册中心中查找源代码控制依赖，并尽可能通过注册中心而不是源代码控制来获取它们。*


- term **--default-registry-url=\<default-registry-url\>**:

*要使用的默认包注册中心 URL，代替 registries.json 配置文件中的设置。*


- term **--configuration=\<configuration\>**:

*使用指定的构建配置进行构建*


- term **--=\<Xcc\>**:

*将标志传递给所有 C 编译器调用。*


- term **--=\<Xswiftc\>**:

*将标志传递给所有 Swift 编译器调用。*


- term **--=\<Xlinker\>**:

*将标志传递给所有链接器调用。*


- term **--=\<Xcxx\>**:

*将标志传递给所有 C++ 编译器调用。*


- term **--triple=\<triple\>**:


- term **--sdk=\<sdk\>**:


- term **--toolchain=\<toolchain\>**:


- term **--swift-sdk=\<swift-sdk\>**:

*用于选择构建时所用的特定 Swift SDK 的过滤条件。*


- term **--sanitize=\<sanitize\>**:

*开启针对错误行为的运行时检查，可选值：address、thread、undefined、scudo。*


- term **--auto-index-store|enable-index-store|disable-index-store**:

*启用或禁用边构建边索引功能。*


- term **--enable-parseable-module-interfaces**:


- term **--jobs=\<jobs\>**:

*构建过程中并行启动的任务数。*


- term **--use-integrated-swift-driver**:


- term **--explicit-target-dependency-import-check=\<explicit-target-dependency-import-check\>**:

*一个标志，表示此次构建应检查各 target 是否只导入了其显式声明的依赖。*


- term **--build-system=\<build-system\>**:


- term **--=\<debug-info-format\>**:

*要使用的调试信息格式。*


- term **--enable-dead-strip|disable-dead-strip**:

*禁用/启用链接器的死代码剥离。*


- term **--disable-local-rpath**:

*禁止默认将 $ORIGIN/@loader_path 添加到 rpath 中。*


- term **--version**:

*显示版本。*


- term **--help**:

*显示帮助信息。*


