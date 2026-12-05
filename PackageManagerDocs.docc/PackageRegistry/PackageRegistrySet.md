# swift package-registry set

@Metadata {
    @PageImage(purpose: icon, source: command-icon)
    @Available("Swift", introduced: "5.9")
}

设置自定义注册中心。

## 概述

使用此子命令在项目级或用户级指定注册中心。

### 项目级

```bash
$ swift package-registry set https://packages.example.com 
```

在项目级，包管理器会对项目中的包使用该注册中心，注册中心设置存储在 `.swiftpm/configuration/registries.json` 中。

### 用户级

传入 `--global` 选项时，包管理器会在用户级设置注册中心：

```bash
$ swift package-registry set --global https://global.example.com 
```

在用户级，包管理器会对该用户的所有项目使用该注册中心，注册中心设置存储在 `~/.swiftpm/configuration/registries.json` 中。


### 注册中心设置

上面的用户级设置所生成的 `registries.json` 大致如下：

```json
{
  "registries" : {
    "[default]" : {
      "url": "https://global.example.com"
    }   
  },
  "version" : 1
}
```

JSON 键 `[default]` 表示位于 `https://global.example.com` 的注册中心是“无作用域”的，当某个作用域找不到关联的注册中心时就会使用它。

### 设置作用域

要设置特定的作用域：

```bash
# project-level
$ swift package-registry set --scope foo https://local.example.com

# user-level
$ swift package-registry set --scope foo --global https://global.example.com  
```

### 移除注册中心

要移除注册中心的指定，请使用 [`swift package-registry unset` 子命令](<doc:PackageRegistryUnset>)。


### 用法

```
package-registry set [--package-path=<package-path>]
  [--cache-path=<cache-path>] [--config-path=<config-path>]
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
  [--disable-local-rpath] [--global] [--scope=<scope>]
  [--allow-insecure-http] <url> [--version] [--help]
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


- term **--global**:

*将设置应用于该用户的所有项目。*


- term **--scope=\<scope\>**:

*将注册中心与指定的作用域关联。*


- term **--allow-insecure-http**:

*允许使用非 HTTPS 的注册中心 URL。*


- term **url**:

*注册中心的 URL。*


- term **--version**:

*显示版本。*


- term **--help**:

*显示帮助信息。*
