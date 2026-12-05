# 使用包注册中心

为 Swift 包管理器配置并使用包注册中心。

## 概述

Swift 包管理器支持从任何实现了 [SE-0292](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0292-package-registry-service.md) 及相应[服务规范](<doc:RegistryServerSpecification>)的包注册中心下载依赖。

在注册中心中，包通过 `scope.package-name` 形式的[包标识符](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0292-package-registry-service.md#package-identity)来识别。

### 配置注册中心

可以在两个级别上为 Swift 包管理器配置注册中心：
 - 项目级：注册中心将用于该项目中的包。设置存储在 `.swiftpm/configuration/registries.json` 中。
 - 用户级：注册中心将用于该用户的所有项目。设置存储在 `~/.swiftpm/configuration/registries.json` 中。

可以使用 [`swift package-registry set` 子命令](<doc:PackageRegistrySet>)来指定注册中心的 URL：

```bash
$ swift package-registry set https://packages.example.com 
```

上面的命令在项目级别将注册中心设置为 `https://packages.example.com`。传入 `--global` 选项可以在用户级别设置注册中心：

```bash
$ swift package-registry set --global https://packages.example.com 
```

生成的 `registries.json` 大致如下：

```json
{
  "registries" : {
    "[default]" : {
      "url": "https://packages.example.com"
    }   
  },
  "version" : 1
}
```

JSON 键 `[default]` 表示 `https://packages.example.com` 上的注册中心是“无作用域”的，当某个作用域找不到关联的注册中心时，就会使用它。

在这个例子中，`https://packages.example.com` 将应用于所有作用域。

### 添加注册中心包依赖

注册中心包依赖在 `Package.swift` 中使用包标识符来声明。例如：

```swift
dependencies: [
    .package(id: "mona.LinkedList", .upToNextMajor(from: "1.0.0")),
],
```

包管理器会查询与包的作用域相对应的注册中心，以解析并下载合适的发布版本。

### 注册中心认证

如果注册中心需要认证，可以使用 [SE-0378](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0378-package-registry-auth.md#new-login-subcommand) 引入的 [`swift package-registry login`](<doc:PackageRegistryLogin>) 子命令进行设置。

目前支持基本认证和令牌认证。

可以通过设置相应的选项（即用户名/密码或访问令牌之一）来提供凭据，也可以在出现提示时输入：

```bash
$ swift package-registry login https://packages.example.com
```

包管理器会将凭据保存到操作系统的凭据存储（例如 macOS 中的钥匙串）或 netrc 文件（默认位于 `~/.netrc`）中，并在发出注册中心 API 请求时自动使用它们。

### 使用注册中心解析依赖

解析注册中心依赖包括以下步骤：
1. 调用[列出包发布版本](<doc:RegistryServerSpecification#4.1.-列出包发布版本>) API，获取包的可用版本。
2. 通过[获取包发布版本的清单](<doc:RegistryServerSpecification#4.3.-获取包发布版本的清单>)来计算依赖图。
3. 确定要使用的包版本。

有关解析依赖的更多信息，请参阅 <doc:ResolvingPackageVersions>。

#### 为源代码控制依赖使用注册中心

下面是一个源代码控制依赖的示例：

```swift
dependencies: [
    .package(url: "https://github.com/mona/LinkedList", .upToNextMajor(from: "1.0.0")),
],
```

注册中心也可以用于源代码控制依赖。这在“混合”依赖图（即同时包含源代码控制依赖和注册中心依赖的依赖图）中特别有用。包管理器会把来源不同的包视为不同的包，因此，如果一个包既作为注册中心依赖（例如 `mona.LinkedList`）被引用，又作为源代码控制依赖（例如 `https://github.com/mona/LinkedList`）被引用，即使它们是同一个包，也会被视为不同的包，从而导致符号冲突。

Swift 包管理器可以通过[查找源代码控制 URL](<doc:RegistryServerSpecification#4.5.-查找为某个-URL-注册的包标识符>)（例如 `https://github.com/mona/LinkedList`），检查它是否与某个包标识符（例如 `mona.LinkedList`）相关联，从而对包进行去重。

可以通过设置以下标志之一，控制包管理器是否以及如何将注册中心与源代码控制依赖结合使用：
- `--disable-scm-to-registry-transformation`（默认）：Swift 包管理器不会将源代码控制依赖转换为注册中心依赖。源代码控制依赖会从其对应的 URL 下载，而注册中心依赖会通过所配置的注册中心（如果有）进行解析和下载。
- `--use-registry-identity-for-scm`：Swift 包管理器会在注册中心中查找源代码控制依赖，并尽可能使用它们在注册中心中的标识，以帮助对两种来源的包进行去重。换句话说，假设 `mona.LinkedList` 是 `https://github.com/mona/LinkedList` 的包标识符，那么包管理器会将依赖图中的这两个引用视为同一个包。
- `--replace-scm-with-registry`：Swift 包管理器会在注册中心中查找源代码控制依赖，并尽可能通过注册中心而不是源代码控制来获取它们。换句话说，包管理器会首先尝试从注册中心下载源代码控制依赖，如果在注册中心中找不到该依赖，再退而克隆源代码仓库。

### 从注册中心下载依赖

注册中心依赖解析完成后，Swift 包管理器可以从注册中心[下载所计算出的包版本的源代码归档](<doc:RegistryServerSpecification#4.4.-下载源代码归档>)。

#### 包安全

作为一项安全特性，Swift 包管理器会对下载的源代码归档执行校验和 TOFU（[首次使用时信任](https://en.wikipedia.org/wiki/Trust_on_first_use)）。有关包管理器如何使用首次使用时信任的更多信息，请参阅 <doc:PackageSecurity>。

#### 验证已签名的包

 [SE-0391](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0391-package-registry-publish.md#package-signing) 为 Swift 包管理器添加了包签名支持。包管理器通过检查 HTTP 响应中是否存在 `X-Swift-Package-Signature-Format` 和 `X-Swift-Package-Signature` 标头，来判断下载的归档是否已签名。

 随后，Swift 包管理器会根据用户的[安全配置](<doc:#安全配置>)执行一系列验证。

有关包管理器注册中心安全特性的更多信息，请参阅 <doc:PackageSecurity#来自包注册中心的签名包>。

### 发布到注册中心

 [`swift package-registry publish`](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0391-package-registry-publish.md#new-package-registry-publish-subcommand) 是一个将包发布版本发布到注册中心的一体化命令。

#### 包签名

注册中心可以选择要求签名。有关已签名注册中心包的更多详细信息，请参阅 <doc:PackageSecurity#来自包注册中心的签名包>。

##### 签名格式

| 签名格式 | 规范 |
| ---------------- | ------------- |
| `cms-1.0.0`      | [SE-391](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0391-package-registry-publish.md#package-signature-format-cms-100) |

由于只支持一种签名格式，Swift 包管理器生成的所有签名都采用 `cms-1.0.0` 格式。

##### 签名内容

###### 源代码归档

签名是分离式的，作为 HTTP 请求的一部分发送给发布 API。它会以 HTTP 标头的形式包含在源代码归档的下载响应中，并且是包发布版本元数据的一部分。

###### 包发布版本元数据

签名是分离式的，作为 HTTP 请求的一部分发送给发布 API。当前的 API 规范没有提供以原始形式获取此元数据的端点。

有关更多详细信息，请参阅[注册中心规范](<doc:RegistryServerSpecification#4.2.2.-包发布版本元数据标准>)。

###### 包清单

`Package.swift` 和特定于版本的清单会被分别签名。签名嵌入在相应的清单文件中。源代码归档是在清单签名**之后**生成并签名的。

```swift
// swift-tools-version: 5.7

import PackageDescription
let package = Package(
    name: "library",
    products: [ .library(name: "library", targets: ["library"]) ],
    targets: [ .target(name: "library") ]
)

// signature: cms-1.0.0;l1TdTeIuGdNsO1FQ0ptD64F5nSSOsQ5WzhM6/7KsHRuLHfTsggnyIWr0DxMcBj5F40zfplwntXAgS0ynlqvlFw==
```

从注册中心获取清单时，Swift 包管理器会通过获取包发布版本元数据，检查包含该清单的源代码归档是否已签名。如果源代码归档已签名而清单未签名，则视为失败。包管理器会从清单中提取并解析签名，然后以类似于[源代码归档签名](<doc:#验证已签名的包>)的方式对其进行验证。

包管理器会执行发布者 TOFU，以确保包的发布者始终保持一致。这意味着清单和源代码归档的签名者必须相同。

为了减少日志量，从而减少干扰，与清单签名验证相关的诊断信息被设为 DEBUG 级别。只有当用户为未签名的包或使用不受信任证书签名的包选择了 `prompt` 选项时，包管理器的行为才会与源代码归档验证相同。

### Swift 包管理器注册中心配置

#### 注册中心到作用域的映射

在解析或下载注册中心包时，包管理器会查看项目级和用户级配置中的注册中心到作用域的映射，以确定为包的作用域指定了哪个注册中心。

例如，给定以下配置文件：

```json
// User-level configuration (~/.swiftpm/configuration/registries.json)
{
  "registries": {
    "[default]": {
      "url": "https://global.example.com"
    },
    "foo": {
      "url": "https://global.example.com"
    },
  },
  "version": 1
}

// Local configuration (.swiftpm/configuration/registries.json)
{
  "registries": {
    "foo": {
      "url": "https://local.example.com"
    }
  },
  "version": 1
}
```

- 对于包 `foo.LinkedList`，使用 `https://local.example.com` 上的注册中心。（本地配置的优先级高于用户级配置。）
- 对于包 `bar.LinkedList`，使用 `https://global.example.com` 上的注册中心。（找不到作用域 `bar` 的映射，因此使用 `[default]`。）
  
#### 安全配置

注册中心的安全配置在用户级的 `registries.json`（`~/.swiftpm/configuration/registries.json`）中指定：

```json
{
  "security": {
    "default": {
      "signing": {
        "onUnsigned": "prompt", // One of: "error", "prompt", "warn", "silentAllow"
        "onUntrustedCertificate": "prompt", // One of: "error", "prompt", "warn", "silentAllow"
        "trustedRootCertificatesPath": "~/.swiftpm/security/trusted-root-certs/",
        "includeDefaultTrustedRootCertificates": true,
        "validationChecks": {
          "certificateExpiration": "disabled", // One of: "enabled", "disabled"
          "certificateRevocation": "disabled"  // One of: "strict", "allowSoftFail", "disabled"
        }
      }
    },
    "registryOverrides": {
      // The example shows all configuration overridable at registry level
      "packages.example.com": {
        "signing": {
          "onUnsigned": "warn",
          "onUntrustedCertificate": "warn",
          "trustedRootCertificatesPath": <STRING>,
          "includeDefaultTrustedRootCertificates": <BOOL>,
          "validationChecks": {
            "certificateExpiration": "enabled",
            "certificateRevocation": "allowSoftFail"
          }
        }
      }
    },
    "scopeOverrides": {
      // The example shows all configuration overridable at scope level
      "mona": {
        "signing": {
          "trustedRootCertificatesPath": <STRING>,
          "includeDefaultTrustedRootCertificates": <BOOL>
        }
      }
    },
    "packageOverrides": {
      // The example shows all configuration overridable at package level
      "mona.LinkedList": {
        "signing": {
          "trustedRootCertificatesPath": <STRING>,
          "includeDefaultTrustedRootCertificates": <BOOL>
        }
      }
    }
  },
  ...
}
```

覆盖有多个级别。包的配置会使用以下各项中的值来计算（按优先级从高到低）：
1. `packageOverrides`（如果有）
1. `scopeOverrides`（如果有）
1. `registryOverrides`（如果有）
1. `default`

上例中的 `default` JSON 对象包含了所有可配置的安全选项，以及没有覆盖时它们的默认值。

- `signing.onUnsigned`：表示包管理器如何处理未签名的包。

  | 选项        | 描述                                               |
  | ------------- | --------------------------------------------------------- |
  | `error`       | 包管理器会拒绝该包并使构建失败。 |
  | `prompt`      | 包管理器会提示用户，询问是否允许该未签名的包。<ul><li>如果选择否，包管理器会拒绝该包并使构建失败。</li><li>如果选择是，并且该包从未被下载过，则会存储它的校验和，用于[校验和 TOFU](<doc:PackageSecurity#首次使用时信任>)。否则，如果该包之前已被下载过，它的校验和必须与之前的值一致，否则包管理器会拒绝该包并使构建失败。</li></ul>包管理器会记录用户的回答，以避免重复提示。 |
  | `warn`        | 包管理器不会提示用户，但会在继续之前发出警告。 |
  | `silentAllow` | 包管理器会允许该未签名的包，既不提示用户，也不发出警告。 |

- `signing.onUntrustedCertificate`：表示包管理器如何处理使用[不受信任证书](<doc:PackageSecurity#受信任与不受信任的证书>)签名的包。

  | 选项        | 描述                                               |
  | ------------- | --------------------------------------------------------- |
  | `error`       | 包管理器会拒绝该包并使构建失败。 |
  | `prompt`      | 包管理器会提示用户，询问是否允许该使用不受信任证书签名的包。<ul><li>如果选择否，包管理器会拒绝该包并使构建失败。</li><li>如果选择是，包管理器会将该包视为未签名的包继续处理。</li></ul>包管理器会记录用户的回答，以避免重复提示。 |
  | `warn`        | 包管理器不会提示用户，但会在继续之前发出警告。 |
  | `silentAllow` | 包管理器会允许该使用不受信任证书签名的包，既不提示用户，也不发出警告。 |

- `signing.trustedRootCertificatesPath`：包含自定义受信任根证书的目录的绝对路径。包管理器会将这些根证书加入其[信任存储](<doc:PackageSecurity#受信任与不受信任的证书>)，用于包签名的证书必须能链接到该存储中的根证书。此配置允许在包、作用域和注册中心级别进行覆盖。
- `signing.includeDefaultTrustedRootCertificates`：表示包管理器是否应将默认的受信任根证书加入其[信任存储](<doc:PackageSecurity#受信任与不受信任的证书>)。此配置允许在包、作用域和注册中心级别进行覆盖。
- `signing.validationChecks`：包签名的验证检查设置。

  | 验证               | 描述                                               |
  | ------------------------ | --------------------------------------------------------------- |
  | `certificateExpiration`  | <ul><li>`enabled`：包管理器会检查下载时的当前时间戳是否在签名证书的有效期内。如果不在，包管理器会拒绝该包并使构建失败。</li><li>`disabled`：包管理器不会执行此检查。</li></ul> |
  | `certificateRevocation`  | 除 `disabled` 外，包管理器都会检查签名证书的吊销状态。目前，包管理器只支持通过 [OCSP](https://www.rfc-editor.org/rfc/rfc6960) 进行吊销检查。<ul><li>`strict`：吊销检查必须成功完成，并且证书必须处于良好状态。如果吊销状态为已吊销或未知（包括不支持吊销检查或吊销检查失败），包管理器会拒绝该包并使构建失败。</li><li>`allowSoftFail`：当且仅当证书已被吊销时，包管理器才会拒绝该包并使构建失败。包管理器允许证书的吊销状态为未知（包括不支持吊销检查或吊销检查失败）。</li><li>`disabled`：包管理器不会执行此检查。</li></ul> |
