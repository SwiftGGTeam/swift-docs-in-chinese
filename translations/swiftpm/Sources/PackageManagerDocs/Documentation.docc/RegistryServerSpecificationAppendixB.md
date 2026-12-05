# 附录 B - 包发布版本元数据 JSON Schema

创建包发布版本请求所接受的 `metadata` 对象的 JSON Schema。

## 概述

[创建包发布版本请求](<doc:RegistryServerSpecification#4.6.-创建包发布版本>)中的 `metadata` 部分必须是一个 [`PackageRelease`](<doc:#PackageRelease-类型>) 类型的 JSON 对象，其定义见下面的 JSON Schema。

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://github.com/swiftlang/swift-package-manager/blob/main/Documentation/PackageRegistry/Registry.md",
  "title": "Package Release Metadata",
  "description": "Metadata of a package release.",
  "type": "object",
  "properties": {
    "author": {
      "type": "object",
      "properties": {
        "name": {
          "type": "string",
          "description": "Name of the author."
        },
        "email": {
          "type": "string",
          "format": "email",
          "description": "Email address of the author."
        },
        "description": {
          "type": "string",
          "description": "A description of the author."
        },
        "organization": {
          "type": "object",
          "properties": {
            "name": {
              "type": "string",
              "description": "Name of the organization."
            },
            "email": {
              "type": "string",
              "format": "email",
              "description": "Email address of the organization."
            },
            "description": {
              "type": "string",
              "description": "A description of the organization."
            },
            "url": {
              "type": "string",
              "format": "uri",
              "description": "URL of the organization."
            },
          },
          "required": ["name"]
        },
        "url": {
          "type": "string",
          "format": "uri",
          "description": "URL of the author."
        },
      },
      "required": ["name"]
    },
    "description": {
      "type": "string",
      "description": "A description of the package release."
    },
    "licenseURL": {
      "type": "string",
      "format": "uri",
      "description": "URL of the package release's license document."
    },
    "originalPublicationTime": {
      "type": "string",
      "format": "date-time",
      "description": "Original publication time of the package release in ISO 8601 format."
    },
    "readmeURL": {
      "type": "string",
      "format": "uri",
      "description": "URL of the README specifically for the package release or broadly for the package."
    },
    "repositoryURLs": {
      "type": "array",
      "description": "Code repository URL(s) of the package release.",
      "items": {
        "type": "string",
        "description": "Code repository URL."
      }
    }
  }
}
```

###### PackageRelease 类型

| 属性                  | 类型                | 描述                                      | 必需 |
| ------------------------- | :-----------------: | ------------------------------------------------ | :------: |
| `author`                  | [Author](<doc:#Author-类型>) | 包发布版本的作者。 | |
| `description`             | String | 对包发布版本的描述。 | |
| `licenseURL`              | String | 包发布版本许可证文档的 URL。 | |
| `originalPublicationTime` | String | 包发布版本最初的发布时间，采用 [ISO 8601] 格式。如果该包发布版本之前已在其他地方发布过，可以设置此项。<br>包注册中心应当独立记录发布时间，并将其作为 `publishedAt` 包含在[包发布版本元数据响应](<doc:RegistryServerSpecification#4.2.-获取包发布版本的信息>)中。<br>如果同时设置了 `originalPublicationTime` 和 `publishedAt`，应当使用 `originalPublicationTime`。 | |
| `readmeURL`       | String | 专门针对该包发布版本或泛指整个包的 README 的 URL。 | |
| `repositoryURLs`  | Array | 包的代码仓库 URL。建议包含同一仓库的所有 URL 变体（例如 SSH、HTTPS）。如果该包没有源代码管理形式，可以是空数组。<br/>设置此属性是包注册中心为[“查找为某个 URL 注册的包标识符”API](<doc:RegistryServerSpecification#4.5.-查找为某个-URL-注册的包标识符>) 获取仓库 URL 到包标识符映射的一种方式。包注册中心也可以选择其他机制，让包作者指定这类映射。 | |

###### Author 类型

| 属性          | 类型                | 描述                                      | 必需 |
| ----------------- | :-----------------: | ------------------------------------------------ | :------: |
| `name`            | String | 作者的名称。 | ✓ |
| `email`           | String | 作者的电子邮件地址。 | |
| `description`     | String | 对作者的描述。 | |
| `organization`    | [Organization](<doc:#Organization-类型>) | 作者所属的组织。 | |
| `url`             | String | 作者的 URL。 | |

###### Organization 类型

| 属性          | 类型                | 描述                                      | 必需 |
| ----------------- | :-----------------: | ------------------------------------------------ | :------: |
| `name`            | String | 组织的名称。 | ✓ |
| `email`           | String | 组织的电子邮件地址。 | |
| `description`     | String | 对组织的描述。 | |
| `url`             | String | 组织的 URL。 | |

[ISO 8601]: https://www.iso.org/iso-8601-date-and-time-format.html "ISO 8601 Date and Time Format"
