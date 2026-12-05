# 包集合

@Metadata {
    @Available("Swift", introduced: "5.5")
}

了解如何创建、发布和使用 Swift 包集合。

## 概述

包集合由 [SE-0291](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0291-package-collections.md) 引入，是经过精心挑选的包及其相关元数据的列表，你可以导入包集合，以便更容易地发现已有的包。

教育工作者和社区意见领袖可以发布包集合来配合课程资料或博客文章，让读者更容易第一次使用某些包，或者为特定任务选择要使用的包。企业可以使用包集合来提供一组可信的包，或者团队一贯使用的一组包。你可以把包集合编写为静态 JSON 文档，发布到网上或在本地文件系统中分发。

### 使用 package-collection 命令行界面

通过 `swift package-collection` 命令行界面，SwiftPM 用户可以订阅包集合。已导入的包集合的内容可供 [libSwiftPM](<doc:SwiftPMAsALibrary>) 的任何客户端访问。

`swift package-collection` 有以下子命令：
- [`add`](<doc:PackageCollectionAdd>)：添加新的集合
- [`describe`](<doc:PackageCollectionDescribe>)：获取某个集合或已导入集合中某个包的元数据
- [`list`](<doc:PackageCollectionList>)：列出已配置的集合
- [`refresh`](<doc:PackageCollectionRefresh>)：刷新已配置的集合
- [`remove`](<doc:PackageCollectionRemove>)：移除一个已配置的集合
- [`search`](<doc:PackageCollectionSearch>)：在已导入的集合中按关键字或模块名搜索包

### 创建包集合

包集合是一个 JSON 文档，其中包含一个包列表以及每个包的元数据。

任何人都可以创建和发布包集合。[swift-package-collection-generator](https://github.com/apple/swift-package-collection-generator) 项目为包集合发布者提供了以下工具：
- [`package-collection-generate`](https://github.com/apple/swift-package-collection-generator/tree/main/Sources/PackageCollectionGenerator)：根据给定的包 URL 列表生成包集合
- [`package-collection-sign`](https://github.com/apple/swift-package-collection-generator/tree/main/Sources/PackageCollectionSigner)：为包集合签名
- [`package-collection-validate`](https://github.com/apple/swift-package-collection-generator/tree/main/Sources/PackageCollectionValidator)：对包集合执行基本验证
- [`package-collection-diff`](https://github.com/apple/swift-package-collection-generator/tree/main/Sources/PackageCollectionDiff)：比较两个包集合，看它们的内容是否不同

所有包集合都必须遵守[集合数据格式](<doc:输入格式>)，SwiftPM 才能使用它们。推荐使用 [`package-collection-generate`](https://github.com/apple/swift-package-collection-generator/tree/main/Sources/PackageCollectionGenerator) 来创建包集合。如果要自行实现，可以通过 [`PackageCollectionsModel` 模块](https://github.com/swiftlang/swift-package-manager/tree/main/Sources/PackageCollectionsModel)使用其数据模型。

#### 输入格式

首先，定义关于集合的顶层元数据：

* `name`：包集合的名称，仅用于显示。
* `overview`：对包集合的描述。**可选。**
* `keywords`：与该集合关联的关键字数组。**可选。**
* `formatVersion`：该集合所遵循的格式版本。目前唯一允许的值是 `1.0`。
* `revision`：该包集合的修订号。**可选。**
* `generatedAt`：生成该包集合时的 ISO 8601 格式日期时间字符串。
* `generatedBy`：该包集合的作者。**可选。**
    * `name`：作者名称。
* `packages`：一个非空的包对象数组。

### 向集合中添加包

`packages` 数组中的每一项都是一个包对象，具有以下属性：

* `url`：包的 URL。目前只支持 Git 仓库 URL。URL 应当使用 HTTPS，可以带有 `.git` 后缀。
* `identity`：如果包已发布到包注册中心，则为包的[标识](<doc:RegistryServerSpecification#3.6.-包标识>)。**可选。**
* `summary`：对包的描述。**可选。**
* `keywords`：与该包关联的关键字数组。**可选。**
* `readmeURL`：包的 README 的 URL。**可选。**
* `license`：包*当前*的许可证信息。**可选。**
    * `url`：许可证文件的 URL。
    * `name`：许可证名称。首选 [SPDX 标识符](https://spdx.org/licenses/)（例如 `Apache-2.0`、`MIT` 等）。如果未知则省略。**可选。**
* `versions`：版本对象数组，表示该包最新和（或）相关的发布版本。

### 为包添加版本

版本对象包含从 `Package.swift` 中提取的元数据，还可以包含来自其他来源的额外元数据：

* `version`：语义化版本字符串。
* `summary`：对该包版本的描述。**可选。**
* `manifests`：一个按 Swift 工具版本组织清单的非空映射。键是（语义化的）工具版本（详见下文），值包括：
    * `toolsVersion`：清单中指定的 Swift 工具版本。
    * `packageName`：包的名称。
    * `targets`：该包版本的 target 数组。
        * `name`：target 名称。
        * `moduleName`：如果该 target 可以作为模块导入，则为模块名称。**可选。**
    * `products`：该包版本的产品数组。
        * `name`：产品名称。
        * `type`：产品类型。它的 JSON 表示必须与 SwiftPM 的 `PackageModel.ProductType` 相同。
        * `target`：该产品的 target 数组。
    * `minimumPlatformVersions`：在 `Package.swift` 中指定的该包版本所支持的平台数组。**可选。**

```json
{
  "5.2": {
    "toolsVersion": "5.2",
    "packageName": "MyPackage",
    "targets": [
      {
        "name": "MyTarget",
        "moduleName": "MyTarget"
      }
    ],
    "products": [
      {
        "name": "MyProduct",
        "type": {
          "library": ["automatic"]
        },
        "targets": ["MyTarget"]
      }
    ],
    "minimumPlatformVersions": [
      {
        "name": "macOS",
        "version": "10.15"
      }
    ]
  }
}
```

* `defaultToolsVersion`：默认清单的 Swift 工具版本。`manifests` 映射的键中必须包含该版本。
* `verifiedCompatibility`：经过测试和验证的兼容平台及 Swift 版本的数组。有效的平台名称包括 `macOS`、`iOS`、`tvOS`、`watchOS`、`Linux`、`Android` 和 `Windows`。Swift 版本应当是语义化版本字符串，并且尽可能具体。**可选。**

```json
{
  "platform": {
    "name": "macOS"
  },
  "swiftVersion": "5.3.2"
}
```

* `license`：该包版本的许可证。**可选。**
    * `url`：许可证文件的 URL。
    * `name`：许可证名称。首选 [SPDX 标识符](https://spdx.org/licenses/)（例如 `Apache-2.0`、`MIT` 等）。如果未知则省略。**可选。**
* `author`：该包版本的作者。**可选。**
    * `name`：该包版本的作者。
* `signer`：该包版本的签名者。**可选。**详情请参阅关于包签名的[文档](<doc:PackageSecurity#包签名>)。
    * `type`：签名者类型。目前唯一有效的值是 `ADP`（Apple Developer Program）。
    * `commonName`：签名证书主体的通用名称（common name）。
    * `organizationalUnitName`：签名证书主体的组织单位名称（organizational unit name）。
    * `organizationName`：签名证书主体的组织名称（organization name）。
* `createdAt`：创建该包版本时的 ISO 8601 格式日期时间字符串。**可选。**

### 特定版本的清单

包集合生成器应当包含来自“默认”清单 `Package.swift` 的数据，以及来自[特定版本清单](<doc:SwiftVersionSpecificPackaging#特定于版本的清单选择>)的数据。

`manifests` 映射的键是 Swift 工具（语义化）版本：
* 对于 `Package.swift`，应使用 `Package.swift` 中指定的工具版本。
* 对于特定版本的清单，应使用文件名中指定的工具版本。例如，对于 `Package@swift-4.2.swift`，工具版本是 `4.2`。清单中的工具版本必须与文件名中的一致。

### 特定版本的标签

包集合不支持[特定版本的标签](<doc:SwiftVersionSpecificPackaging#解析远程依赖时的特定于版本的标签>)。

### 配置文件

与包集合相关的配置保存在文件 `~/.swiftpm/config/collections.json` 中。它记录了用户已配置的集合列表以及各种偏好设置，例如通过 [`package-collection add` 命令](<doc:PackageCollectionAdd>)的 `--trust-unsigned` 和 `--skip-signature-check` 标志所设置的偏好。

> Note: 这个文件由 Swift 包管理器命令管理，用户不应手动编辑它。

## 示例

```json
{
  "name": "Sample Package Collection",
  "overview": "This is a sample package collection listing made-up packages.",
  "keywords": ["sample package collection"],
  "formatVersion": "1.0",
  "revision": 3,
  "generatedAt": "2020-10-22T06:03:52Z",
  "packages": [
    {
      "url": "https://www.example.com/repos/RepoOne.git",
      "summary": "Package One",
      "readmeURL": "https://www.example.com/repos/RepoOne/README",
      "license": {
        "name": "Apache-2.0",
        "url": "https://www.example.com/repos/RepoOne/LICENSE"
      },
      "versions": [
        {
          "version": "0.1.0",
          "summary": "Fixed a few bugs",
          "manifests": {
            "5.1": {
              "toolsVersion": "5.1",
              "packageName": "PackageOne",
              "targets": [
                {
                  "name": "Foo",
                  "moduleName": "Foo"
                }
              ],
              "products": [
                {
                  "name": "Foo",
                  "type": {
                    "library": ["automatic"]
                  },
                  "targets": ["Foo"]
                }
              ]
            }
          },
          "defaultToolsVersion": "5.1",
          "verifiedCompatibility": [
            {
              "platform": { "name": "macOS" },
              "swiftVersion": "5.1"
            },
            {
              "platform": { "name": "iOS" },
              "swiftVersion": "5.1"
            },
            {
              "platform": { "name": "Linux" },
              "swiftVersion": "5.1"
            }
          ],
          "license": {
            "name": "Apache-2.0",
            "url": "https://www.example.com/repos/RepoOne/LICENSE"
          },
          "createdAt": "2020-10-21T09:25:36Z"
        }
      ]
    },
    {
      "url": "https://www.example.com/repos/RepoTwo.git",
      "summary": "Package Two",
      "readmeURL": "https://www.example.com/repos/RepoTwo/README",
      "versions": [
        {
          "version": "2.1.0",
          "manifests": {
            "5.2": {
              "toolsVersion": "5.2",
              "packageName": "PackageTwo",
              "targets": [
                {
                  "name": "Bar",
                  "moduleName": "Bar"
                }
              ],
              "products": [
                {
                  "name": "Bar",
                  "type": {
                    "library": ["automatic"]
                  },
                  "targets": ["Bar"]
                }
              ]
            }
          },
          "defaultToolsVersion": "5.2"
        },
        {
          "version": "1.8.3",
          "manifests": {
            "5.0": {
              "toolsVersion": "5.0",
              "packageName": "PackageTwo",
              "targets": [
                {
                  "name": "Bar",
                  "moduleName": "Bar"
                }
              ],
              "products": [
                {
                  "name": "Bar",
                  "type": {
                    "library": ["automatic"]
                  },
                  "targets": ["Bar"]
                }
              ]
            }
          },
          "defaultToolsVersion": "5.0"
        }
      ]
    }
  ]
}
```

## 保护包集合

### 为集合签名

[为包集合签名](<doc:PackageSecurity#已签名的包集合>)可以证明其真实性并保护其完整性。签名是可选的。用户在添加[未签名的集合](<doc:PackageCollectionAdd#未签名的包集合>)之前会被提示确认。用于为包集合签名的证书必须满足一系列[要求](<doc:PackageSecurity#签名证书的要求>)。如果不满足这些要求，包管理器会返回错误。

关于包管理器实现的安全特性的更多信息，请参阅 <doc:PackageSecurity>。

### 安全风险

虽然签名可以为包集合提供一定程度的保护，降低其内容被恶意攻击者修改的风险，但它无法防范以下攻击途径：
- **签名剥离**：攻击者从已签名的集合中移除签名，使其作为未签名的集合被下载，从而绕过签名检查。对此，发布者应当公开说明该集合是已签名的；当一个本应已签名的集合出现“未签名”警告时，SwiftPM 用户应当中止 `add` 操作。
- **签名替换**：攻击者可能修改集合，然后使用另一个证书重新签名，冒充同一实体或伪装成其他实体；只要[签名有效](<doc:PackageCollectionAdd#已签名的包集合>)，SwiftPM 就会接受它。

为了防御这些攻击，包管理器提供了证书固定配置，让集合发布者可以：
- 要求对其集合进行签名检查——用于防御“签名剥离”。
- 限制可用于签名的证书——用于防御“签名替换”。

集合发布者定义证书固定配置的流程如下：
1. 编辑 [`PackageCollectionSourceCertificatePolicy`](https://github.com/swiftlang/swift-package-manager/blob/main/Sources/PackageCollections/PackageCollections%2BCertificatePolicy.swift)，在 `defaultSourceCertPolicies` 字典中添加一个条目：

```swift
private static let defaultSourceCertPolicies: [String: CertificatePolicyConfig] = [
    // The key should be the "host" component of the package collection URL.
    // This would require all package collections hosted on this domain to be signed.
    "www.example.com": CertificatePolicyConfig(
        // The signing certificate must have this subject user ID
        certPolicyKey: CertificatePolicyKey.default(subjectUserID: "exampleUserID"),
        /*
         To compute base64-encoded string of a certificate:
         let certificateURL = URL(fileURLWithPath: <path to DER-encoded root certificate file>)
         let certificateData = try Data(contentsOf: certificateURL)
         let base64EncoodedCertificate = certificateData.base64EncodedString()
         */
        base64EncodedRootCerts: ["<base64-encoded root certificate>"]
    )
]
```

2. 发起一个 pull request 以供审核。请求者必须能够证明自己的身份以及对该域名的所有权：
    - 请求者必须提供实际的证书文件（DER 编码）。SwiftPM 团队会验证证书链是否有效，以及 PR 中提供的值是否正确。
    - 请求者必须添加一条引用该 pull request 的 TXT 记录。SwiftPM 团队会运行 `dig -t txt <DOMAIN>` 进行验证。这可以作为域名所有权的证明。
3. 更改被接受后，会在下一个 SwiftPM 版本中生效。

由于证书固定配置与网络域名相关联，它只能应用于托管在网上的已签名集合（即 URL 以 `https://` 开头），而不包括位于本地文件系统中的集合（即 URL 以 `file://` 开头）。
