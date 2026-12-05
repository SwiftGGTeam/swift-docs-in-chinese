# swift package-registry login

@Metadata {
    @PageImage(purpose: icon, source: command-icon)
    @Available("Swift", introduced: "5.9")
}

登录到注册中心。

## 概述

包管理器会使用注册中心服务的登录 API 验证凭据。如果返回成功响应，凭据会被持久保存到操作系统的凭据存储中（例如 macOS 中的钥匙串）。在非 macOS 平台上，或者提供了 `--netrc` 标志时，凭据会被持久保存到用户级的 .netrc 文件中（默认位于 `~/.netrc`）。位于 ~/.swiftpm/configuration/registries.json 的用户级配置文件也会随之更新。

`url` 应为注册中心的基础 URL（例如 `https://example-registry.com`）。如果登录 API 端点的位置不是 `/login`（例如 `https://example-registry.com/api/v1/login`），请提供完整的 URL。

URL 必须使用 HTTPS。

下表列出了支持的认证类型及其必需的选项：

| 认证方式   | 必需的选项        |
| ----------------------- | ------------------------- |
| 基本认证（Basic）                   |  --username, --password   |
| 令牌认证（Token）                   |  --token                  |

该工具会分析所提供的选项来确定认证类型，并在缺少密码或令牌时提示输入（即交互模式）。例如，如果只提供了 `--username`，工具会假定使用基本认证，并提示输入密码。

在非交互模式下，请根据需要提供 `--password` 或 `--token` 选项，或者确保凭据存储中已有相应的密钥。

如果不支持操作系统的凭据存储，工具会在把凭据写入安全性较低的 netrc 文件之前提示用户确认。使用 `--no-confirm` 可以禁用此确认。

要强制使用 netrc 文件而不是操作系统的凭据存储，请传入 `--netrc` 标志。

### 示例：基本认证（macOS，交互式）

```bash
> swift package-registry login https://example-registry.com \
    --username jappleseed
Enter password for 'jappleseed':

Login successful.
Credentials have been saved to the operating system's secure credential store.
```

钥匙串中会添加一个 `example-registry.com` 条目。

包管理器更新了 `registries.json`，表明 `example-registry.com` 需要基本认证：

{
  "authentication": {
    "example-registry.com": {
      "type": "basic"
    },
    ...
  },
  ...
}

### 示例：基本认证（不支持操作系统的凭据存储，交互式）

```bash
> swift package-registry login https://example-registry.com \
    --username jappleseed
Enter password for 'jappleseed':

Login successful.

WARNING: Secure credential store is not supported on this platform.
Your credentials will be written out to netrc file.
Continue? (Yes/No): Yes

Credentials have been saved to netrc file.
```
netrc 文件中会添加一个 `example-registry.com` 条目：

```bash
machine example-registry.com
login jappleseed
password alpine
```

包管理器会更新 `registries.json`，表明 example-registry.com 需要基本认证：

```json
{
  "authentication": {
    "example-registry.com": {
      "type": "basic"
    },
    ...
  },
  ...
}
```

### 示例：基本认证（使用 netrc 文件而不是操作系统的凭据存储，交互式）

```bash
> swift package-registry login https://example-registry.com \
    --username jappleseed
    --netrc
Enter password for 'jappleseed':

Login successful.

WARNING: You choose to use netrc file instead of the operating system's secure credential store. 
Your credentials will be written out to netrc file.
Continue? (Yes/No): Yes

Credentials have been saved to netrc file.
```

netrc 文件中会添加一个 `example-registry.com` 条目：

```bash
machine example-registry.com
login jappleseed
password alpine
```

包管理器会更新 `registries.json`，表明 `example-registry.com` 需要基本认证：

```json
{
  "authentication": {
    "example-registry.com": {
      "type": "basic"
    },
    ...
  },
  ...
}
```

### 示例：基本认证（不支持操作系统的凭据存储，非交互式）

```bash
> swift package-registry login https://example-registry.com \
    --username jappleseed \
    --password alpine \
    --no-confirm
    
Login successful.
Credentials have been saved to netrc file.
```

netrc 文件中会添加一个 `example-registry.com` 条目：

```bash
machine example-registry.com
login jappleseed
password alpine
```
包管理器会更新 `registries.json`，表明 `example-registry.com` 需要基本认证：

```json
{
  "authentication": {
    "example-registry.com": {
      "type": "basic"
    },
    ...
  },
  ...
}
```

### 示例：基本认证（不支持操作系统的凭据存储，非交互式，非默认登录 URL）

```bash
> swift package-registry login https://example-registry.com/api/v1/login \
    --username jappleseed \
    --password alpine \
    --no-confirm
    
Login successful.
Credentials have been saved to netrc file.
```
netrc 文件中会添加一个 `example-registry.com` 条目：

```bash
machine example-registry.com
login jappleseed
password alpine
```
包管理器会更新 `registries.json`，表明 `example-registry.com` 需要基本认证：

```json
{
  "authentication": {
    "example-registry.com": {
      "type": "basic",
      "loginAPIPath": "/api/v1/login"
    },
    ...
  },
  ...
}
```

### 示例：令牌认证

```bash
> swift package-registry login https://example-registry.com \
    --token jappleseedstoken
```
如果支持操作系统的凭据存储，会在其中添加一个 `example-registry.com` 条目；否则会添加到用户级的 netrc 文件中：

```bash
machine example-registry.com
login token
password jappleseedstoken
```
包管理器会更新 `registries.json`，表明 `example-registry.com` 需要令牌认证：

```json
{
  "authentication": {
    "example-registry.com": {
      "type": "token"
    },
    ...
  },
  ...
}
```

### 用法

```
package-registry login [--package-path=<package-path>]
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
  [--disable-local-rpath] [<url>] [--username=<username>]
  [--password=<password>] [--token=<token>]
  [--token-file=<token-file>] [--no-confirm] [--version]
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


- term **url**:

*注册中心的 URL。*


- term **--username=\<username\>**:

*注册中心的用户名。*


- term **--password=\<password\>**:

*注册中心的密码。*


- term **--token=\<token\>**:

*注册中心的访问令牌。*


- term **--token-file=\<token-file\>**:

*包含访问令牌的文件的路径。*


- term **--no-confirm**:

*允许不经确认就写入 netrc 文件。*


- term **--version**:

*显示版本。*


- term **--help**:

*显示帮助信息。*

