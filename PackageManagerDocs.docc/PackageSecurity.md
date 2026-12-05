# 包安全

了解包管理器实现的安全特性。

## 首次使用时信任

包管理器会记录所下载包版本的**指纹**，以便实现[首次使用时信任](https://en.wikipedia.org/wiki/Trust_on_first_use)（TOFU）。也就是说，当某个包版本第一次被下载时，包管理器相信它下载到的内容是正确的，并要求之后下载的同一包版本具有相同的指纹。如果指纹发生变化，可能意味着该包已遭到篡改，包管理器会发出警告或返回错误。

根据包版本的下载来源不同，用作其指纹的值也不同：

| 包版本来源 | 指纹 |
| ---------------------- | ----------- |
| Git 仓库         | 该修订版本的 Git 哈希 |
| 包注册中心       | 源代码归档文件的校验和 |

包管理器把每个包的版本指纹保存在 `~/.swiftpm/security/fingerprints` 目录下的单个文件中。
  - 对于 Git 仓库中的包，指纹文件名的形式为 `{PACKAGE_NAME}-{REPOSITORY_URL_HASH}.json`（例如 `LinkedList-5ddbcf15.json`）。
  - 对于包注册中心中的包，指纹文件名的形式为 `{PACKAGE_ID}.json`（例如 `mona.LinkedList.json`）。

对于从包注册中心获取的包，包管理器要求所有包注册中心为其托管的包提供一致的指纹。如果归档文件是第一次下载，包管理器会[获取该包发布版本的元数据](<doc:RegistryServerSpecification#4.2.-获取包发布版本的信息>)，以得到预期的校验和。否则，包管理器会将校验和与之前下载时保存在本地存储（`~/.swiftpm/security/fingerprints/`）中的值进行比较。

如果各个包注册中心提供的指纹相互冲突，包管理器会报告错误。你可以把 [build](<doc:SwiftBuild>) 选项 `--resolver-fingerprint-checking` 设为 `warn`（默认值为 `strict`），将该错误降级为警告。

### 包签名

#### 来自包注册中心的签名包

包注册中心可以支持或要求签名。要为包发布版本签名，包作者需要为 [`swift package-registry publish`](<doc:PackageRegistryPublish>) 子命令设置 `signing-identity` 选项（用于从操作系统的身份存储中读取，例如 macOS 中的钥匙串），或者设置 `private-key-path` 和 `cert-chain-paths` 选项（用于从文件中读取），以便包管理器找到签名密钥和证书。

如果包管理器已知证书链的根证书和中间证书，包作者只需要在 `cert-chain-paths` 中提供叶签名证书。

否则，包作者应当以 `cert-chain-paths` 的形式提供完整的证书链，使所有证书都包含在签名中，这样包管理器之后才能重建证书链进行验证。这同样适用于 `signing-identity`。也就是说，你可以把 `signing-identity` 与 `cert-chain-paths` 结合使用，来提供完整的证书链。

如果签名证书的根证书不在包管理器的默认信任存储中，包作者有责任告知包的使用者把该根证书加入他们本地的[信任根](<doc:PackageSecurity#受信任与不受信任的证书>)目录，否则下载时[签名验证](<doc:验证已签名的包>)可能会因为签名证书不受信任而失败。

关于签名的包注册中心包的更多信息，请参阅 <doc:UsingSwiftPackageRegistry#发布到注册中心>。

##### 验证已签名的包

包管理器通过检查 HTTP 响应中是否存在 `X-Swift-Package-Signature-Format` 和 `X-Swift-Package-Signature` 头部，来判断下载的归档文件是否已签名。

然后，它会根据用户的[安全配置](<doc:UsingSwiftPackageRegistry#安全配置>)执行一系列验证。
- 如果归档文件未签名，包管理器会根据 `signing.onUnsigned` 配置报错、提示、警告或允许。
- 如果归档文件已签名，包管理器会验证签名以及签名证书链。

###### 受信任与不受信任的证书

如果一个证书能链接到包管理器信任存储中的任意根证书，它就是受信任的。信任存储包括：
- 包管理器的默认信任存储（如果 `signing.includeDefaultTrustedRootCertificates` 为 `true`）。
- 在 `signing.trustedRootCertificatesPath` 配置的受信任根目录中的自定义根证书。证书必须采用 DER 编码。

否则，该证书就是不受信任的，并按照 `signing.onUntrustedCertificate` 配置进行处理。如果用户选择在证书不受信任的情况下继续，包管理器会把它当作未签名的包来处理。

###### 证书策略

包管理器要求所有用于包签名的证书都带有“代码签名”（code signing）扩展密钥用法扩展。它们还必须满足 [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280) 中的核心策略，具体由 [swift-certificates](https://github.com/apple/swift-certificates) 实现。

用户可以分别通过 `signing.validationChecks.certificateExpiration` 和 `signing.validationChecks.certificateRevocation` 配置来设置证书过期检查和吊销检查。注意，吊销检查隐式地要求进行过期检查。

如果签名证书无效，包管理器在从包注册中心或包集合下载时会拒绝该归档文件。

#### 已签名的包集合

包集合的发布者可以[对集合签名以保护其内容](<doc:PackageCollections#保护包集合>)不被篡改。如果集合已签名，包管理器会在导入之前检查签名是否有效；如果以下任何一项检查失败，则返回错误：
- 文件内容（不含签名）必须与生成签名时所用的内容一致。换句话说，这项检查用于确认集合在签名之后是否被修改过。
- 签名证书必须满足所有[要求](<doc:#签名证书的要求>)。

由于对包集合签名是可选的，包管理器会在用户添加[未签名的集合](<doc:PackageCollectionAdd#未签名的包集合>)之前提示用户确认。

 [`package-collection-sign`](https://github.com/apple/swift-package-collection-generator/tree/main/Sources/PackageCollectionSigner) 可以帮助发布者为包集合签名。要生成签名，你需要提供：
 - 要签名的包集合文件。
 - 一个 DER 编码的代码签名证书。
 - 该证书的 PEM 编码私钥。
 - 该证书的完整证书链。

 签名后的包集合会多出一个 `signature` 对象：

 ```json
 {
   ...,
   "signature": {
     "signature": "<SIGNATURE>",
     "certificate": {
       "subject": {
         "commonName": "Jane Doe",
         ...
       },
       "issuer": {
         "commonName": "Sample CA",
         ...
       }
     }
   }
 }
 ```

 - 包管理器使用签名字符串（以 `"<SIGNATURE>"` 表示）来验证集合文件的内容在签名之后未被篡改。当用户把集合[添加](<doc:PackageCollectionAdd>)到其配置的集合列表中时，包管理器会对集合进行签名。签名中包含证书的公钥和证书链。
 - `certificate` 包含从签名证书中提取的详细信息。`subject.commonName` 应与发布者的名称一致，以便用户识别。证书的根证书必须[安装在用户的机器上并受信任](<doc:PackageCollectionAdd#受信任的根证书>)。

关于添加已签名的包集合的更多信息，请参阅 <doc:PackageCollectionAdd#已签名的包集合>。

###### 签名证书的要求

用于为包集合签名的证书必须满足以下要求，这些要求会在生成签名（发布者）和验证签名（Swift 包管理器用户）时进行检查和强制执行：
- 执行签名或验证的时间点必须在签名证书的有效期内。
- 证书的“扩展密钥用法”（Extended Key Usage）扩展必须包含“代码签名”（Code Signing）。
- 证书必须使用 256 位 EC 密钥（为增强安全性而推荐）或 2048 位 RSA 密钥。
- 证书不得被吊销。证书颁发机构必须支持 OCSP，这意味着证书必须带有“证书颁发机构信息访问”（Certificate Authority Information Access）扩展，其中包含 OCSP 方法，并指定响应程序的 URL。
- 证书链有效，并且根证书必须受信任。

来自 [developer.apple.com](https://developer.apple.com) 的、未过期且未被吊销的 Swift Package Collection 证书满足上述所有条件。

###### 受信任的根证书

由于生成集合签名需要证书，签名检查的一部分就是验证证书及其证书链，并确保根证书受信任。

在 Apple 平台上，操作系统预装的所有根证书都会自动受信任。用户可以把额外需要信任的证书放到 `~/.swiftpm/config/trust-root-certs` 目录中。

在非 Apple 平台上，除了随[证书固定配置](<doc:PackageCollections#保护包集合>)一起提供的证书之外，默认没有任何受信任的根证书。只有位于 `~/.swiftpm/config/trust-root-certs` 中的证书才受信任。这意味着除非设置了 `trust-root-certs` 目录，否则签名检查总会失败。

用户可以获取某个发布者的根证书并将其保存到 `~/.swiftpm/config/trust-root-certs`，以明确表示信任该发布者及其发布的所有集合。根证书必须采用 DER 编码。由于包管理器信任某个根证书下的所有证书链，因此根据所安装的根证书不同，有些发布者可能已经被隐式信任，用户无需逐一明确指定。

使用 `package-collection-sign` 工具时，作为签名集合输入的根证书会被自动信任。然而，当包管理器用户尝试添加该集合时，根证书必须预装在操作系统中（仅限 Apple 平台），或者位于 `~/.swiftpm/config/trust-root-certs` 目录中（所有平台），或者随[证书固定配置](<doc:PackageCollections#保护包集合>)一起提供，否则[签名检查](<doc:PackageCollectionAdd#已签名的包集合>)会失败。集合发布者应当提供其所用的 DER 编码根证书的下载，以便用户在需要时调整自己的设置。
