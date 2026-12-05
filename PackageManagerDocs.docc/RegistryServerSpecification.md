# Swift 包注册中心服务规范

了解 SwiftPM 包注册中心服务的规范。

### 1. 表示法

本文档使用以下术语和约定。

本文档中的关键词“MUST”（必须）、“MUST NOT”（不得）、“REQUIRED”（必需）、“SHALL”（应）、“SHALL NOT”（不应）、“SHOULD”（应当）、“SHOULD NOT”（不应当）、“RECOMMENDED”（推荐）、“MAY”（可以）和“OPTIONAL”（可选）按照 [RFC 2119] 中的描述进行解释。

本规范使用 [RFC 5234] 中描述的扩展巴科斯-诺尔范式（ABNF）表示法，以及 [Unicode 技术标准 #18][UAX18] 中描述的 Unicode 正则表达式语法。

在路径中接受参数的 API 端点使用 [RFC 6570] 中描述的统一资源标识符（URI）模板来表示。

### 2. 定义

本文档中使用的以下术语具有所示的含义。

- *包*（Package）：一个具名的 Swift 源代码集合，按照 `Package.swift` 清单文件组织成一个或多个模块。
- *作用域*（Scope）：由包注册中心分配的、对相关包的逻辑分组。
- *发布版本*（Release）：包在应用了一组特定更改之后的状态，由所分配的版本号唯一标识。
- *版本号*（Version Number）：按照[语义化版本规范（SemVer）][SemVer]为包发布版本分配的标识符。
- *优先级*（Precedence）：按照[语义化版本规范（SemVer）][SemVer]定义的版本号之间的相对顺序。

### 3. 约定

本文档在描述客户端与服务器之间的交互时采用以下约定。

#### 3.1. 应用层协议

客户端和服务器必须（MUST）通过使用传输层安全（TLS）的安全连接进行通信，并使用 `https` URI 方案。

示例中使用 HTTP 1.1 不具有规范性。客户端和服务器可以（MAY）使用任何版本的 HTTP 协议按照本规范进行通信。

#### 3.2. 身份验证

服务器可以（MAY）要求客户端在请求访问包和包发布版本的信息时进行身份验证。

如果客户端在未提供凭据的情况下向需要身份验证的端点发送请求，服务器应当（SHOULD）以状态码 `401`（Unauthorized）响应。当客户端提供了有效凭据但无权访问所请求的资源时，服务器可以（MAY）以状态码 `404`（Not Found）或 `403`（Forbidden）响应。

服务器可以（MAY）使用自己选择的任何身份验证模型。不过，推荐（RECOMMENDED）使用像 [OAuth 2.0][RFC 6749] 这样基于作用域、可撤销的授权框架。

#### 3.3. 错误处理

服务器必须（MUST）使用 [RFC 7807] 中描述的“问题详情”（problem details）对象向客户端传达任何错误。例如，客户端请求某个包不存在的发布版本，会收到以下响应：

```http
HTTP/1.1 404
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "release not found"
}
```

#### 3.4. 速率限制

服务器可以（MAY）通过以状态码 `429`（Too Many Requests）响应，来限制客户端发出的请求数量。

```http
HTTP/1.1 429
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en
Retry-After: 60

{
   "detail": "try again in 60 seconds"
}
```

客户端应当（SHOULD）遵循响应中提供的任何 `Retry-After` 头部值的指示，以免重试请求压垮服务器。推荐（RECOMMENDED）客户端在重试逻辑中引入随机抖动，以避免[惊群效应][thundering herd effect]。

#### 3.5. API 版本控制

包注册中心 API 是有版本的。

API 版本号用十进制整数表示。本提案被接受的版本构成初始版本 `1`。后续修订应当（SHOULD）按顺序编号（`2`、`3`，依此类推）。

API 版本号应当（SHOULD）遵循语义化版本中关于主版本的约定。非破坏性更改，例如添加新端点、为现有端点添加新的可选参数，或以向后兼容的方式为现有端点添加新信息，不应当（SHOULD NOT）需要新版本。破坏性更改，例如以不向后兼容的方式移除或更改现有端点，必须（MUST）对应一个新版本。

客户端应当（SHOULD）设置 `Accept` 头部字段来指定请求的 API 版本。

```http
GET /mona/LinkedList/list HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1+json
```

有效的 `Accept` 头部字段值由以下规则描述：

```abnf
    version     = "1"       ; The API version
    mediatype   = "json" /  ; JSON (default media type)
                  "zip"  /  ; Zip archives, used for package releases
                  "swift"   ; Swift file, used for package manifest
    accept      = "application/vnd.swift.registry" [".v" version] ["+" mediatype]
```

服务器必须（MUST）设置 `Content-Type` 头部字段，其值为响应对应的内容类型。

除非另有明确说明，服务器必须（MUST）设置 `Content-Version` 头部字段，其值为响应的 API 版本号。

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Version: 1
```

如果客户端发送的请求没有 `Accept` 头部，服务器可以（MAY）以状态码 `400 Bad Request` 响应，或者使用自己选择的 API 版本处理该请求，并确保相应地设置 `Content-Type` 和 `Content-Version` 头部。

如果客户端发送的请求带有指定了未知或无效 API 版本的 `Accept` 头部，服务器应当（SHOULD）以状态码 `400`（Bad Request）响应。

```http
HTTP/1.1 400 Bad Request
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "invalid API version"
}
```

如果客户端发送的请求带有指定了有效但不受支持的 API 版本的 `Accept` 头部，服务器应当（SHOULD）以状态码 `415`（Unsupported Media Type）响应。

```http
HTTP/1.1 415 Unsupported Media Type
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "unsupported API version"
}
```

#### 3.6. 包标识

包可以在其清单中将外部包声明为依赖。每个包依赖都可以对允许使用的版本指定要求。

外部包依赖本身也可能有一个或多个外部包依赖，称为<dfn>传递依赖</dfn>。当多个包有共同的依赖时，Swift 包管理器会在一个称为<dfn>包解析</dfn>的过程中确定应使用该包的哪个版本（如果存在满足所有指定要求的版本）。

每个外部包都由 `scope.package-name` 形式的带作用域标识符唯一标识。

##### 3.6.1 包作用域

*作用域*为包注册中心内的相关包提供命名空间。包作用域由字母数字字符和连字符组成。连字符不能出现在作用域的开头或结尾，也不能在作用域中连续出现。包作用域的最大长度为 39 个字符。有效的包作用域与以下正则表达式模式匹配：

```regexp
\A[a-zA-Z0-9](?:[a-zA-Z0-9]|-(?=[a-zA-Z0-9])){0,38}\z
```

包作用域不区分大小写（例如 `mona` ≍ `MONA`）。

##### 3.6.2. 包名称

包的*名称*在一个作用域内唯一标识一个包。包名称由字母数字字符、下划线和连字符组成。连字符和下划线不能出现在名称的开头或结尾，也不能在名称中连续出现。包名称的最大长度为 100 个字符。有效的包名称与以下正则表达式模式匹配：

```regexp
\A[a-zA-Z0-9](?:[a-zA-Z0-9]|[-_](?=[a-zA-Z0-9])){0,99}\z
```

包名称不区分大小写（例如 `LinkedList` ≍ `LINKEDLIST`）。

### 4. 端点

服务器必须（MUST）响应以下端点：

| 链接                 | 方法 | 路径                                                      | 描述                                       |
| -------------------- | ------ | --------------------------------------------------------- | ------------------------------------------------- |
| [\[1\]](<doc:#4.1.-列出包发布版本>) | `GET`  | `/{scope}/{name}`                                         | 列出包发布版本                             |
| [\[2\]](<doc:#4.2.-获取包发布版本的信息>) | `GET`  | `/{scope}/{name}/{version}`                               | 获取包发布版本的元数据              |
| [\[3\]](<doc:#4.3.-获取包发布版本的清单>) | `GET`  | `/{scope}/{name}/{version}/Package.swift{?swift-version}` | 获取包发布版本的清单              |
| [\[4\]](<doc:#4.4.-下载源代码归档>) | `GET`  | `/{scope}/{name}/{version}.zip`                           | 下载包发布版本的源代码归档     |
| [\[5\]](<doc:#4.5.-查找为某个-URL-注册的包标识符>) | `GET`  | `/identifiers{?url}`                                      | 查找为某个 URL 注册的包标识符   |
| [\[6\]](<doc:#4.6.-创建包发布版本>) | `PUT`  | `/{scope}/{name}/{version}`                               | 创建包发布版本                          |

服务器还应当（SHOULD）响应针对上述每个端点的 `HEAD` 请求。

客户端可以（MAY）发送带星号（`*`）的 `OPTIONS` 请求，以确定服务器允许的通信选项。服务器可以（MAY）以一个 `Link` 头部响应，其中包含一个 `service-doc` 关系类型的条目，链接到本文档，以及一个 `service-desc` 关系类型的条目，链接到 OpenAPI 规范。

* * *

<a name="endpoint-1"></a>

#### 4.1. 列出包发布版本

客户端可以（MAY）向与表达式 `/{scope}/{name}` 匹配的 URI 发送 `GET` 请求，以获取某个包的可用发布版本列表。客户端应当（SHOULD）将 `Accept` 头部设为 `application/vnd.swift.registry.v1+json`，并且可以（MAY）在请求的 URI 后附加 `.json` 扩展名。

```http
GET /mona/LinkedList HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1+json
```

如果在所请求的位置找到了包，服务器应当（SHOULD）以状态码 `200`（OK）和 `Content-Type` 头部 `application/json` 响应。否则，服务器应当（SHOULD）以状态码 `404`（Not Found）响应。

服务器应当（SHOULD）以一个 JSON 文档响应，其中包含所请求包的发布版本。

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Version: 1
Content-Length: 508
Link: <https://github.com/mona/LinkedList>; rel="canonical",
      <ssh://git@github.com:mona/LinkedList.git>; rel="alternate",
      <https://packages.example.com/mona/LinkedList/1.1.1>; rel="latest-version",
      <https://github.com/sponsors/mona>; rel="payment"

{
    "releases": {
        "1.1.1": {
            "url": "https://packages.example.com/mona/LinkedList/1.1.1"
        },
        "1.1.0": {
            "url": "https://packages.example.com/mona/LinkedList/1.1.0",
            "problem": {
                "status": 410,
                "title": "Gone",
                "detail": "this release was removed from the registry"
            }
        },
        "1.0.0": {
            "url": "https://packages.example.com/mona/LinkedList/1.0.0"
        }
    }
}
```

响应体必须（MUST）包含一个嵌套在顶层 `releases` 键下的 JSON 对象，其键是发布版本的版本号，其值是包含以下字段的对象：

| 键       | 类型   | 描述                           | 要求级别 |
| --------- | ------ | ------------------------------------- | ----------------- |
| `url`     | String | 发布版本资源的位置。 | 可选（OPTIONAL）          |
| `problem` | Object | 一个[问题详情][RFC 7807]对象。 | 可选（OPTIONAL）          |

服务器可以（MAY）使用 `url` 键为发布版本指定 URL。如果提供了 `url` 键，客户端应当（SHOULD）使用它的值来定位发布版本。否则，客户端应当（SHOULD）在原始主机上展开 URI 模板 `/{scope}/{name}/{version}` 来定位发布版本。

服务器应当（SHOULD）使用[“问题详情”][RFC 7807]对象来传达某个包发布版本不可用。对于关联了 `problem` 的任何发布版本，客户端应当（SHOULD）在包解析时将其视为不可用。

如果存在已发布的发布版本，服务器应当（SHOULD）使用带有 `latest-version` 关系的 `Link` 头部字段，在响应中提供指向该包优先级最高的已发布版本的链接。

服务器应当（SHOULD）按优先级顺序列出发布版本，从优先级最高的版本开始。不过，客户端不应当（SHOULD NOT）假定响应中的版本有任何特定顺序。

服务器可以（MAY）包含一个 `canonical` 关系类型的 `Link` 条目，用于定位包的源代码仓库。

服务器可以（MAY）包含一个或多个 `alternate` 关系类型的 `Link` 条目，用于其他源代码仓库位置。

服务器可以（MAY）对结果进行分页，方法是在响应中提供一个包含以下任意关系的 `Link` 头部字段：

| 名称    | 描述                             |
| ------- | --------------------------------------- |
| `next`  | 紧接着的下一页结果。     |
| `last`  | 最后一页结果。               |
| `first` | 第一页结果。              |
| `prev`  | 紧接着的上一页结果。 |

例如，分页结果第三页的响应中的 `Link` 头部字段：

```http
Link: <https://packages.example.com/mona/HashMap/5.0.3>; rel="latest-version",
      <https://packages.example.com/mona/HashMap?page=1>; rel="first",
      <https://packages.example.com/mona/HashMap?page=2>; rel="previous",
      <https://packages.example.com/mona/HashMap?page=4>; rel="next",
      <https://packages.example.com/mona/HashMap?page=10>; rel="last"
```

服务器可以（MAY）在响应中包含额外的 `Link` 条目，例如带有 `payment` 关系、用于赞助包维护者的条目。

<a name="endpoint-2"></a>

#### 4.2. 获取包发布版本的信息

客户端可以（MAY）向与表达式 `/{scope}/{name}/{version}` 匹配的 URI 发送 `GET` 请求，以获取某个发布版本的信息。客户端应当（SHOULD）将 `Accept` 头部设为 `application/vnd.swift.registry.v1+json`，并且可以（MAY）在请求的 URI 后附加 `.json` 扩展名。

```http
GET /mona/LinkedList/1.1.1 HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1+json
```

如果在所请求的位置找到了发布版本，服务器应当（SHOULD）以状态码 `200`（OK）和 `Content-Type` 头部 `application/json` 响应。否则，服务器应当（SHOULD）以状态码 `404`（Not Found）响应。

```http
HTTP/1.1 200 OK
Content-Version: 1
Content-Type: application/json
Content-Length: 720
Link: <https://packages.example.com/mona/LinkedList/1.1.1>; rel="latest-version",
      <https://packages.example.com/mona/LinkedList/1.0.0>; rel="predecessor-version"
{
  "id": "mona.LinkedList",
  "version": "1.1.1",
  "resources": [
    {
      "name": "source-archive",
      "type": "application/zip",
      "checksum": "a2ac54cf25fbc1ad0028f03f0aa4b96833b83bb05a14e510892bb27dea4dc812",
      "signing": {
        "signatureBase64Encoded": "l1TdTeIuGdNsO1FQ0ptD64F5nSSOsQ5WzhM6/7KsHRuLHfTsggnyIWr0DxMcBj5F40zfplwntXAgS0ynlqvlFw==",
        "signatureFormat": "cms-1.0.0"
      }
    }
  ],
  "metadata": { ... },
  "publishedAt": "2023-02-16T04:00:00.000Z"
}
```

响应体应当（SHOULD）包含一个具有以下字段的 JSON 对象：

| 键           | 类型   | 描述                               | 必需 |
| ------------- | ------ | ----------------------------------------- | :------: |
| `id`          | String | 带命名空间的包标识符。        | ✓ |
| `version`     | String | 包发布版本的版本号。       | ✓ |
| `resources`   | Array  | 该发布版本可用的资源。  | ✓ |
| `metadata`    | Object | 关于该发布版本的附加信息。 | ✓ |
| `publishedAt` | String | 由包注册中心记录的包发布版本的发布时间，采用 [ISO 8601] 格式的日期时间字符串。另请参阅 `metadata` 中相关的 [`originalPublicationTime`](<doc:RegistryServerSpecificationAppendixB>)。 | |

服务器应当（SHOULD）以一个包含以下条目的 `Link` 头部响应：

| 关系              | 描述                                                                          |
| --------------------- | ------------------------------------------------------------------------------------ |
| `latest-version`      | 该包优先级最高的已发布版本                              |
| `successor-version`   | 按优先级排序时该包的下一个已发布版本（如果存在）       |
| `predecessor-version` | 按优先级排序时该包的上一个已发布版本（如果存在） |

带有 `latest-version` 关系的链接可以（MAY）对应于所请求的发布版本。

##### 4.2.1. 包发布版本资源

`resources` 数组中的每个元素都是一个具有以下键的 JSON 对象：

| 键        | 类型    | 描述                                                                |
| ---------- | ------- | -------------------------------------------------------------------------- |
| `name`     | String  | 资源的名称。                                                  |
| `type`     | String  | 资源的内容类型。                                          |
| `checksum` | String  | 资源 SHA256 摘要的十六进制表示。        |
| `signing`  | Object  | 关于签名的信息。仅当资源已签名时才需要。  |

`signing` JSON 对象包含以下键：

| 键                      | 类型    | 描述                                       |
| ------------------------ | ------- | ------------------------------------------------- |
| `signatureBase64Encoded` | String  | 资源的签名，采用 base64 编码。         |
| `signatureFormat`        | String  | 签名格式。（例如 `cms-1.0.0`）         |

资源对象应当（SHOULD）具有以下 `name` 和 `type` 值组合之一：

| 名称               | 内容类型      | 描述                        |
| ------------------ | ----------------- | ---------------------------------- |
| `source-archive`   | `application/zip` | 包源代码的归档文件。     |

一个发布版本不得（MUST NOT）拥有多个具有相同 `name` 和 `type` 值组合的资源对象。

##### 4.2.2. 包发布版本元数据标准

 [附录 B](<doc:RegistryServerSpecificationAppendixB>) 定义了包发布版本元数据的 JSON Schema，这些元数据作为[“创建包发布版本”](<doc:#4.6.-创建包发布版本>)请求的一部分提交。服务器可以（MAY）通过扩展该 Schema 来允许和（或）填充额外的元数据。[“获取包发布版本的信息”](<doc:#4.2.-获取包发布版本的信息>) API 响应中的 `metadata` 键会同时包含用户提供的元数据和服务器填充的元数据。

 <a name="endpoint-3"></a>

#### 4.3. 获取包发布版本的清单

客户端可以（MAY）向与表达式 `/{scope}/{name}/{version}/Package.swift` 匹配的 URI 发送 `GET` 请求，以获取某个发布版本的包清单。客户端应当（SHOULD）将 `Accept` 头部设为 `application/vnd.swift.registry.v1+swift`。

```http
GET /mona/LinkedList/1.1.1/Package.swift HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1+swift
```

如果在所请求的位置找到了发布版本，服务器应当（SHOULD）以状态码 `200`（OK）和 `Content-Type` 头部 `text/x-swift` 响应。否则，服务器应当（SHOULD）以状态码 `404`（Not Found）响应。

```http
HTTP/1.1 200 OK
Cache-Control: public, immutable
Content-Type: text/x-swift
Content-Disposition: attachment; filename="Package.swift"
Content-Length: 361
Content-Version: 1
Link: <http://packages.example.com/mona/LinkedList/1.1.1/Package.swift?swift-version=4>; rel="alternate"; filename="Package@swift-4.swift"; swift-tools-version="4.0",
      <http://packages.example.com/mona/LinkedList/1.1.1/Package.swift?swift-version=4.2>; rel="alternate"; filename="Package@swift-4.2.swift"; swift-tools-version="4.2"

// swift-tools-version:5.0
import PackageDescription

let package = Package(
    name: "LinkedList",
    products: [
        .library(name: "LinkedList", targets: ["LinkedList"])
    ],
    targets: [
        .target(name: "LinkedList"),
        .testTarget(name: "LinkedListTests", dependencies: ["LinkedList"]),
    ],
    swiftLanguageVersions: [.v4, .v5]
)
```

服务器应当（SHOULD）在响应中提供 `Content-Length` 头部，其值为清单的字节大小。

服务器应当（SHOULD）在响应中提供 `Content-Disposition` 头部，其值设为 `attachment`，并带有一个 `filename` 参数，该参数等于清单文件的名称（例如“Package.swift”）。

由于响应内容（即清单）不应当（SHOULD NOT）随 API 版本的不同而变化，服务器可以（MAY）省略 `Content-Version` 头部。

推荐（RECOMMENDED）客户端和服务器支持 [RFC 7234] 中描述的缓存。

对于发布版本的源代码归档中每个文件名与以下正则表达式模式匹配的特定版本包清单文件，服务器必须（MUST）在 `Link` 头部字段中包含一个对应的值：

```regexp
\APackage@swift-(\d+)(?:\.(\d+))?(?:\.(\d+))?.swift\z
```

每个链接值都应当（SHOULD）具有 `alternate` 关系类型、一个设为特定版本包清单文件名的 `filename` 属性（例如 `Package@swift-4.swift`），以及一个设为该包清单文件所指定的 [Swift 工具版本][Swift tools version]的 `swift-tools-version` 属性（例如，对于以注释 `// swift-tools-version:4.0` 开头的清单，该值为 `4.0`）。

##### 4.3.1. swift-version 查询参数

客户端可以（MAY）指定 `swift-version` 查询参数，以请求特定 Swift 版本的清单。

```http
GET /mona/LinkedList/1.1.1/Package.swift?swift-version=4.2 HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1+swift
```

如果包中包含名为 `Package@swift-{swift-version}.swift` 的文件，服务器应当（SHOULD）以状态码 `200`（OK）响应，并在响应体中返回该文件的内容。

```http
HTTP/1.1 200 OK
Cache-Control: public, immutable
Content-Type: text/x-swift
Content-Disposition: attachment; filename="Package@swift-4.2.swift"
Content-Length: 361
Content-Version: 1

// swift-tools-version:4.2
import PackageDescription

let package = Package(
    name: "LinkedList",
    products: [
        .library(name: "LinkedList", targets: ["LinkedList"])
    ],
    targets: [
        .target(name: "LinkedList"),
        .testTarget(name: "LinkedListTests", dependencies: ["LinkedList"]),
    ],
    swiftLanguageVersions: [.v3, .v4]
)
```

否则，服务器应当（SHOULD）以状态码 `303`（See Other）响应，并重定向到不带限定的 `Package.swift` 资源。

```http
HTTP/1.1 303 See Other
Content-Version: 1
Location: https://packages.example.com/mona/LinkedList/1.1.1/Package.swift
```

<a name="endpoint-4"></a>

#### 4.4. 下载源代码归档

客户端可以（MAY）向与表达式 `/{scope}/{name}/{version}.zip` 匹配的 URI 发送 `GET` 请求，以获取某个发布版本的源代码归档。客户端应当（SHOULD）将 `Accept` 头部设为 `application/vnd.swift.registry.v1+zip`，并且必须（MUST）在请求的路径后附加 `.zip` 扩展名。

```http
GET /mona/LinkedList/1.1.1.zip HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1+zip
```

如果在所请求的位置找到了发布版本，服务器应当（SHOULD）以状态码 `200`（OK）和 `Content-Type` 头部 `application/zip` 响应。否则，服务器应当（SHOULD）以状态码 `404`（Not Found）响应。

```http
HTTP/1.1 200 OK
Accept-Ranges: bytes
Cache-Control: public, immutable
Content-Type: application/zip
Content-Disposition: attachment; filename="LinkedList-1.1.1.zip"
Content-Length: 2048
Content-Version: 1
Digest: sha-256=oqxUzyX7wa0AKPA/CqS5aDO4O7BaFOUQiSuyfepNyBI=
Link: <https://mirror-japanwest.example.com/mona-LinkedList-1.1.1.zip>; rel=duplicate; geo=jp; pri=10; type="application/zip"
X-Swift-Package-Signature-Format: cms-1.0.0
X-Swift-Package-Signature: l1TdTeIuGdNsO1FQ0ptD64F5nSSOsQ5WzhM6/7KsHRuLHfTsggnyIWr0DxMcBj5F40zfplwntXAgS0ynlqvlFw==
```

服务器必须（MUST）在响应中提供 `Content-Length` 头部，其值为归档文件的字节大小。对于响应超过预期内容长度的任何请求，客户端应当（SHOULD）终止该请求。

服务器可以（MAY）在响应中提供包含源代码归档加密摘要的 `Digest` 头部。

服务器应当（SHOULD）在响应中提供 `Content-Disposition` 头部，其值设为 `attachment`，并带有一个 `filename` 参数，该参数等于包名后跟连字符（`-`）、版本号和文件扩展名（例如“LinkedList-1.1.1.zip”）。

由于响应内容（即源代码归档）不应当（SHOULD NOT）随 API 版本的不同而变化，服务器可以（MAY）省略 `Content-Version` 头部。

推荐（RECOMMENDED）客户端和服务器支持 [RFC 7233] 中描述的范围请求，以及 [RFC 7234] 中描述的缓存。

如果发布版本已签名，服务器必须（MUST）在响应中包含 `X-Swift-Package-Signature-Format` 和 `X-Swift-Package-Signature` 头部。

##### 4.4.1. 完整性验证

客户端必须（MUST）使用 `GET /{scope}/{name}/{version}` 响应中相关 `source-archive` 资源的 `checksum` 值来验证所下载源代码归档的完整性，如 [4.2.1](<doc:#4.2.1.-包发布版本资源>) 中所述。

客户端还应当（SHOULD）使用源代码归档响应的 `Digest` 头部中提供的任何值来验证完整性（可以使用命令 `shasum -b -a 256 LinkedList-1.1.1.zip | cut -f1 | xxd -r -p | base64`）。

##### 4.4.2. 下载位置

服务器可以（MAY）使用带有 `duplicate` 关系的 `Link` 头部字段来指定镜像或多个下载位置，如 [RFC 6249] 中所述。客户端可以（MAY）使用这些信息来确定其首选的下载策略。

服务器可以（MAY）以状态码 `303`（See Other）响应，将客户端重定向到另一台主机下载源代码归档。客户端不得（MUST NOT）跟随降级为不安全连接的重定向。客户端应当（SHOULD）限制重定向的次数，以防止重定向循环。

例如，服务器使用签名 URL 将客户端重定向到内容分发网络（CDN）进行下载：

```http
HTTP/1.1 303 See Other
Location: https://example.cdn.com/LinkedList-1.1.1.zip?key=XXXXXXXXXXXXXXXXX
```

```http
GET /LinkedList-1.1.1.zip?key=XXXXXXXXXXXXXXXXX HTTP/1.1
Host: example.cdn.com
Accept: application/vnd.swift.registry.v1+zip
```

```http
HTTP/1.1 200 OK
Accept-Ranges: bytes
Cache-Control: public, immutable
Content-Type: application/zip
Content-Disposition: attachment; filename="LinkedList-1.1.1.zip"
Content-Length: 2048
Content-Version: 1
Digest: sha-256=a2ac54cf25fbc1ad0028f03f0aa4b96833b83bb05a14e510892bb27dea4dc812
```

##### 4.4.3. 签名验证

客户端必须（MUST）根据签名格式和配置验证已签名归档文件的签名。签名信息也可以在 `GET /{scope}/{name}/{version}` 响应中相关的 `source-archive` 资源里找到，如 [4.2.1](<doc:#4.2.1.-包发布版本资源>) 中所述。

<a name="endpoint-5"></a>

#### 4.5. 查找为某个 URL 注册的包标识符

客户端可以（MAY）向与表达式 `/identifiers?url={url}` 匹配的 URI 发送 `GET` 请求，以获取与某个 URL 关联的包标识符。客户端应当（SHOULD）将 `Accept` 头部设为 `application/vnd.swift.registry.v1+json`。

```http
GET /identifiers?url=https://github.com/mona/LinkedList HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1
```

客户端必须（MUST）为 `url` 查询参数提供一个 URL。如果没有指定 `url` 参数，服务器应当（SHOULD）以状态码 `400`（Bad Request）响应。

如果有一个或多个包标识符与指定的 URL 关联，服务器应当（SHOULD）以状态码 `200`（OK）和 `Content-Type` 头部 `application/json` 响应。否则，服务器应当（SHOULD）以状态码 `404`（Not Found）响应。

服务器应当（SHOULD）以一个 JSON 文档响应，其中包含指定 URL 的包标识符。

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Version: 1

{
    "identifiers": [
      "mona.LinkedList"
    ]
}
```

响应体必须（MUST）包含一个嵌套在顶层 `identifiers` 键下的包标识符字符串数组。

推荐（RECOMMENDED）客户端和服务器支持 [RFC 7234] 中描述的缓存。

##### 4.5.1 URL 到包标识符的映射

作为[包发布版本元数据](<doc:#4.2.2.-包发布版本元数据标准>) JSON 对象的一部分，`repositoryURLs` 数组可用于指定与某个包标识符关联的 URL。这是服务器为此 API 获取 URL 到包标识符映射的一种方式。

服务器可以（MAY）选择其他机制，让包作者指定这些映射。

服务器应当（SHOULD）验证包作者对相应仓库的所有权声明。

<a name="endpoint-6"></a>

#### 4.6. 创建包发布版本

客户端可以（MAY）向与表达式 `/{scope}/{name}/{version}` 匹配的 URI 发送 `PUT` 请求，以发布包的一个发布版本。客户端必须（MUST）提供一个以 multipart 表单数据编码的请求体，其中包含以下部分：

| 键                        | Content-Type               | 描述                               | 要求级别 |
| -------------------------- | -------------------------- | ----------------------------------------- | ----------------- |
| `source-archive`           | `application/zip`          | 包的源代码归档。        | 必需（REQUIRED）          |
| `source-archive-signature` | `application/octet-stream` | 源代码归档的签名。      | 可选（OPTIONAL）          |
| `metadata`                 | `application/json`         | 关于该发布版本的附加信息。 | 可选（OPTIONAL）          |
| `metadata-signature`       | `application/octet-stream` | 元数据的签名。            | 可选（OPTIONAL）          |

客户端必须（MUST）将 `Content-Type` 头部设为 `multipart/form-data`。`boundary` 可以是任意字符串。

客户端可以（MAY）为 `Content-Transfer-Encoding` 头部使用任何有效值（例如 `binary`）。

客户端应当（SHOULD）将 `Content-Length` 头部设为请求体的总字节大小。

客户端应当（SHOULD）将 `Accept` 头部设为 `application/vnd.swift.registry.v1+json`。

如果源代码归档已签名，客户端必须（MUST）设置 `X-Swift-Package-Signature-Format` 头部，其值为签名格式。

```http
PUT /mona/LinkedList/1.1.1 HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1+json
Content-Type: multipart/form-data;boundary="boundary"
Content-Length: 336
Expect: 100-continue
X-Swift-Package-Signature-Format: cms-1.0.0

--boundary
Content-Disposition: form-data; name="source-archive"
Content-Type: application/zip
Content-Length: 32
Content-Transfer-Encoding: base64

gHUFBgAAAAAAAAAAAAAAAAAAAAAAAA==

--boundary
Content-Disposition: form-data; name="source-archive-signature"
Content-Type: application/octet-stream
Content-Length: 88
Content-Transfer-Encoding: base64

l1TdTeIuGdNsO1FQ0ptD64F5nSSOsQ5WzhM6/7KsHRuLHfTsggnyIWr0DxMcBj5F40zfplwntXAgS0ynlqvlFw==

--boundary
Content-Disposition: form-data; name="metadata"
Content-Type: application/json
Content-Transfer-Encoding: quoted-printable
Content-Length: 3

{ "repositoryURLs": [] }

--boundary
Content-Disposition: form-data; name="metadata-signature"
Content-Type: application/octet-stream
Content-Length: 88
Content-Transfer-Encoding: base64

M6TdTeIuGdNsO1FQ0ptD64F5nSSOsQ5WzhM6/7KsHRuLHfTsggnyIWr0DxMcBj5F40zfplwntXAgS0ynlqvlFw==

```

对于任何创建包发布版本的请求，服务器应当（SHOULD）要求客户端进行身份验证。推荐（RECOMMENDED）使用多因素身份验证。

客户端可以（MAY）以任意顺序发布发布版本。例如，如果某个包已有 `1.0.0` 和 `2.0.0` 发布版本，客户端可以（MAY）发布新的 `1.0.1` 或 `1.1.0` 发布版本。

一旦某个发布版本被发布，与该发布版本关联的任何资源（包括其源代码归档）都不得（MUST NOT）更改。

如果某个包在指定版本上已经存在发布版本，服务器应当（SHOULD）以状态码 `409`（Conflict）响应。

```http
HTTP/1.1 409 Conflict
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "a release with version 1.0.0 already exists"
}
```

推荐（RECOMMENDED）服务器针对作用域被转移给新所有者之后发布包的新版本制定相应策略。例如，现有包的下一个发布版本以新的主版本号发布，或者只在转移 45 天之后才发布。

如果客户端提供了 `Expect` 头部，服务器应当（SHOULD）在以状态码 `100 (Continue)` 响应之前，检查该请求能否成功。不支持 expectation 的服务器应当（SHOULD）以状态码 `417 (Expectation Failed)` 响应。对此，客户端可以（MAY）移除 `Expect` 头部并重试请求。

```http
HTTP/1.1 417 (Expectation Failed)
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "expectations aren't supported"
}
```

对这个端点的支持是可选的（OPTIONAL）。服务器应当（SHOULD）以状态码 `405`（Method Not Allowed）响应，来表明不支持发布。

```http
HTTP/1.1 405 (Method Not Allowed)
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "publishing isn't supported"
}
```

服务器可以（MAY）以同步或异步方式响应。更多信息请参阅 [4.6.3](<doc:#4.6.3.-同步和异步发布>)。

##### 4.6.1. 源代码归档

客户端必须（MUST）包含一个名为 `source-archive` 的 multipart 部分，其中包含发布版本的源代码归档。客户端应当（SHOULD）将 `Content-Type` 头部设为 `application/zip`，并将 `Content-Length` 头部设为 Zip 归档文件的字节大小。

```http
--boundary
Content-Disposition: form-data; name="source-archive"
Content-Type: application/zip
Content-Length: 32
Content-Transfer-Encoding: base64

gHUFBgAAAAAAAAAAAAAAAAAAAAAAAA==
```

客户端应当（SHOULD）使用 `swift package archive-source` 工具为发布版本创建源代码归档。

服务器可以（MAY）分析包，以评估其可用性、执行安全测试，或以其他方式评估软件质量。服务器可以（MAY）出于任何原因拒绝发布某个包发布版本，并以状态码 `422`（Unprocessable Entity）响应。

```http
HTTP/1.1 422 Unprocessable Entity
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "package doesn't contain a valid manifest (Package.swift) file"
}
```

服务器应当（SHOULD）使用 `swift package compute-checksum` 工具计算校验和，当客户端随后请求[下载该发布版本的源代码归档](<doc:#4.4.-下载源代码归档>)时，在响应中提供该校验和。

##### 4.6.2. 包发布版本元数据

客户端可以（MAY）包含一个名为 `metadata` 的 multipart 部分，其中包含关于该发布版本的附加信息。客户端应当（SHOULD）将 `Content-Type` 头部设为 `application/json`，并将 `Content-Length` 头部设为 JSON 文档的字节大小。包发布版本元数据必须（MUST）基于 [JSON Schema](<doc:RegistryServerSpecificationAppendixB>)，如 [4.2.2](<doc:#4.2.2.-包发布版本元数据标准>) 中所述。

```http
--boundary
Content-Disposition: form-data; name="metadata"
Content-Type: application/json
Content-Length: 226
Content-Transfer-Encoding: quoted-printable

{
  "description": "One thing links to another.",
  "repositoryURLs": ["https://github.com/mona/LinkedList"],
  "licenseURL": "https://www.apache.org/licenses/LICENSE-2.0",
  "author": {
      "name": "Mona Lisa Octocat"
  }
}

```

服务器可以（MAY）允许和（或）填充发布版本的额外元数据。

服务器可以（MAY）把 [JSON Schema](<doc:RegistryServerSpecificationAppendixB>) 中的任何属性以及它自己定义的额外元数据设为必需。

如果客户端提供了无效的 JSON 文档，服务器应当（SHOULD）以状态码 `422`（Unprocessable Entity）或 `413`（Payload Too Large）响应，并且可以（MAY）在响应体中传达验证错误的详细信息。

```http
HTTP/1.1 422 Unprocessable Entity
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en

{
   "detail": "invalid JSON provided for release metadata"
}
```

##### 4.6.3. 同步和异步发布

服务器可以（MAY）以同步或异步方式响应发布新包发布版本的请求。

客户端可以（MAY）通过包含 `respond-async` 令牌和可选 `wait` 偏好的 `Prefer` 头部字段，表明自己倾向于异步处理，如 [RFC 7240] 中所述。

```http
PUT /mona/LinkedList/1.1.1 HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1
Prefer: respond-async, wait=300
```

###### 4.6.3.1. 同步发布

如果以同步方式处理，服务器必须（MUST）以状态码 `201`（Created）响应，表明包发布版本已发布。该响应还应当（SHOULD）包含一个 `Location` 头部，其值为新发布版本的 URL。

```http
HTTP/1.1 201 Created
Content-Version: 1
Location: https://packages.example.com/github.com/mona/LinkedList/1.1.1
```

客户端可以（MAY）设置超时，以保证每个请求都能及时得到响应。

###### 4.6.3.2. 异步发布

如果以异步方式处理，服务器必须（MUST）以状态码 `202`（Accepted）响应，以确认请求正在处理中。该响应必须（MUST）包含一个 `Location` 头部，其值为客户端可以轮询以获取进度更新的 URL；还应当（SHOULD）包含一个 `Retry-After` 头部，给出预计处理完成的时间。服务器可以（MAY）把状态资源端点放在自己选择的 URI 上。不过，推荐（RECOMMENDED）使用非顺序、随机生成的标识符。

```http
HTTP/1.1 202 Accepted
Content-Version: 1
Location: https://packages.example.com/submissions/90D8CC77-A576-47AE-A531-D6402C4E33BC
Retry-After: 120
```

客户端可以（MAY）向服务器在响应发布请求时提供的位置发送 `GET` 请求，以查看该过程的当前状态。

```http
GET /submissions/90D8CC77-A576-47AE-A531-D6402C4E33BC HTTP/1.1
Host: packages.example.com
Accept: application/vnd.swift.registry.v1
```

如果异步发布请求仍在处理中，服务器应当（SHOULD）以状态码 `202`（Accepted）响应，并提供一个 `Retry-After` 头部，给出预计处理完成的时间。服务器可以（MAY）在响应体中包含额外的详细信息。

```http
HTTP/1.1 202 Accepted
Content-Version: 1
Content-Type: application/json
Retry-After: 120

{
  "status": "Processing (2/3 steps complete)",
  "steps": {
    {"name": "Validate metadata", "status": "complete"},
    {"name": "Verify package manifest", "status": "complete"},
    {"name": "Scan for vulnerabilities", "status": "pending"}
  }
}
```

如果异步发布请求已成功处理完毕，服务器应当（SHOULD）以状态码 `301`（Moved Permanently）响应，并提供一个 `Location` 头部，其值为该包发布版本的 URL。

```http
HTTP/1.1 301 Moved Permanently
Content-Version: 1
Location: https://packages.example.com/mona/LinkedList/1.1.1
```

如果异步发布请求失败，服务器应当（SHOULD）以适当的客户端错误状态码（`4xx`）响应。

```http
HTTP/1.1 400 Bad Request
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en
Location: https://packages.example.com/submissions/90D8CC77-A576-47AE-A531-D6402C4E33BC

{
   "detail": "invalid package"
}
```

客户端可以（MAY）向服务器在响应发布请求时提供的位置发送 `DELETE` 请求，以取消该过程。

如果发布新包发布版本的请求失败，服务器在立即响应时传达该失败的方式，必须（MUST）与响应客户端轮询状态时的方式相同。

如果服务器正在异步处理发布某个包发布版本的请求，而客户端又向该服务器发出发布同一发布版本的请求，服务器必须（MUST）以状态码 `409`（Conflict）响应。

```http
HTTP/1.1 409 Conflict
Content-Version: 1
Content-Type: application/problem+json
Content-Language: en
Location: https://packages.example.com/submissions/90D8CC77-A576-47AE-A531-D6402C4E33BC

{
   "detail": "already processing a request to publish this package version"
}
```

如果服务器已处理完一个发布某个包发布版本但失败的请求，而客户端又向该服务器发出发布同一发布版本的请求，服务器应当（SHOULD）再次尝试发布该发布版本。服务器可以（MAY）拒绝处理后续发布该包发布版本的请求，并以状态码 `409`（Conflict）响应。

### 5. 规范性参考文献

* [RFC 2119]：Key words for use in RFCs to Indicate Requirement Levels
* [RFC 3230]：Instance Digests in HTTP
* [RFC 3986]：Uniform Resource Identifier (URI): Generic Syntax
* [RFC 3987]：Internationalized Resource Identifiers (IRIs)
* [RFC 5234]：Augmented BNF for Syntax Specifications: ABNF
* [RFC 5843]：Additional Hash Algorithms for HTTP Instance Digests
* [RFC 6249]：Metalink/HTTP: Mirrors and Hashes
* [RFC 6570]：URI Template
* [RFC 7159]：The JavaScript Object Notation (JSON) Data Interchange Format
* [RFC 7230]：Hypertext Transfer Protocol (HTTP/1.1): Message Syntax and Routing
* [RFC 7231]：Hypertext Transfer Protocol (HTTP/1.1): Semantics and Content
* [RFC 7233]：Hypertext Transfer Protocol (HTTP/1.1): Range Requests
* [RFC 7234]：Hypertext Transfer Protocol (HTTP/1.1): Caching
* [RFC 7240]：Prefer Header for HTTP
* [RFC 7578]：Returning Values from Forms: multipart/form-data
* [RFC 7807]：Problem Details for HTTP APIs
* [RFC 8288]：Web Linking
* [SemVer]：Semantic Versioning

### 6. 资料性参考文献

* [BCP 13] Media Type Specifications and Registration Procedures
* [RFC 6749]：The OAuth 2.0 Authorization Framework
* [RFC 8446]：The Transport Layer Security (TLS) Protocol Version 1.3
* [RFC 8631]：Link Relation Types for Web Services
* [JSON-LD]：A JSON-based Serialization for Linked Data
* [Schema.org]：A shared vocabulary for structured data.
* [OAS]：OpenAPI Specification

## Topics

### 附录

- <doc:RegistryServerSpecificationAppendixA>
- <doc:RegistryServerSpecificationAppendixB>

[UAX18]: https://unicode.org/reports/tr18/
[BCP 13]: https://tools.ietf.org/html/rfc6838 "Media Type Specifications and Registration Procedures"
[RFC 2119]: https://tools.ietf.org/html/rfc2119 "Key words for use in RFCs to Indicate Requirement Levels"
[RFC 3230]: https://tools.ietf.org/html/rfc5843 "Instance Digests in HTTP"
[RFC 3986]: https://tools.ietf.org/html/rfc3986 "Uniform Resource Identifier (URI): Generic Syntax"
[RFC 3987]: https://tools.ietf.org/html/rfc3987 "Internationalized Resource Identifiers (IRIs)"
[RFC 5234]: https://tools.ietf.org/html/rfc5234 "Augmented BNF for Syntax Specifications: ABNF"
[RFC 5843]: https://tools.ietf.org/html/rfc5843 "Additional Hash Algorithms for HTTP Instance Digests"
[RFC 6249]: https://tools.ietf.org/html/rfc6249 "Metalink/HTTP: Mirrors and Hashes"
[RFC 6570]: https://tools.ietf.org/html/rfc6570 "URI Template"
[RFC 6749]: https://tools.ietf.org/html/rfc6749 "The OAuth 2.0 Authorization Framework"
[RFC 7159]: https://tools.ietf.org/html/rfc7159 "The JavaScript Object Notation (JSON) Data Interchange Format"
[RFC 7230]: https://tools.ietf.org/html/rfc7230 "Hypertext Transfer Protocol (HTTP/1.1): Message Syntax and Routing"
[RFC 7231]: https://tools.ietf.org/html/rfc7231 "Hypertext Transfer Protocol (HTTP/1.1): Semantics and Content"
[RFC 7233]: https://tools.ietf.org/html/rfc7233 "Hypertext Transfer Protocol (HTTP/1.1): Range Requests"
[RFC 7234]: https://tools.ietf.org/html/rfc7234 "Hypertext Transfer Protocol (HTTP/1.1): Caching"
[RFC 7240]: https://tools.ietf.org/html/rfc7240 "Prefer Header for HTTP"
[RFC 7578]: https://tools.ietf.org/html/rfc7578 "Returning Values from Forms: multipart/form-data"
[RFC 7807]: https://tools.ietf.org/html/rfc7807 "Problem Details for HTTP APIs"
[RFC 8288]: https://tools.ietf.org/html/rfc8288 "Web Linking"
[RFC 8446]: https://tools.ietf.org/html/rfc8446 "The Transport Layer Security (TLS) Protocol Version 1.3"
[RFC 8631]: https://tools.ietf.org/html/rfc8631 "Link Relation Types for Web Services"
[IANA Link Relations]: https://www.iana.org/assignments/link-relations/link-relations.xhtml
[JSON-LD]: https://w3c.github.io/json-ld-syntax/ "JSON-LD 1.1: A JSON-based Serialization for Linked Data"
[SemVer]: https://semver.org/ "Semantic Versioning"
[Schema.org]: https://schema.org/
[SoftwareSourceCode]: https://schema.org/SoftwareSourceCode
[DUST]: https://doi.org/10.1145/1462148.1462151 "Bar-Yossef, Ziv, et al. Do Not Crawl in the DUST: Different URLs with Similar Text. Association for Computing Machinery, 17 Jan. 2009. January 2009"
[OAS]: https://swagger.io/specification/ "OpenAPI Specification"
[GitHub / Swift Package Management Service]: https://forums.swift.org/t/github-swift-package-management-service/30406
[RubyGems]: https://rubygems.org "RubyGems: The Ruby community’s gem hosting service"
[PyPI]: https://pypi.org "PyPI: The Python Package Index"
[npm]: https://www.npmjs.com "The npm Registry"
[crates.io]: https://crates.io "crates.io: The Rust community’s crate registry"
[CocoaPods]: https://cocoapods.org "A dependency manager for Swift and Objective-C Cocoa projects"
[thundering herd effect]: https://en.wikipedia.org/wiki/Thundering_herd_problem "Thundering herd problem"
[offline cache]: https://yarnpkg.com/features/offline-cache "Offline Cache | Yarn - Package Manager"
[XCFramework]: https://developer.apple.com/cn/videos/play/wwdc2019/416/ "WWDC 2019 Session 416: Binary Frameworks in Swift"
[SE-0272]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0272-swiftpm-binary-dependencies.md "Package Manager Binary Dependencies"
[Swift tools version]: https://github.com/swiftlang/swift-package-manager/blob/9b9bed7eaf0f38eeccd0d8ca06ae08f6689d1c3f/Documentation/Usage.md#swift-tools-version-specification "Swift Tools Version Specification"
[ISO 8601]: https://www.iso.org/iso-8601-date-and-time-format.html "ISO 8601 Date and Time Format"
