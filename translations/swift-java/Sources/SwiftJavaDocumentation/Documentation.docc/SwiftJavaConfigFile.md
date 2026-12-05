# swift-java.config

可以使用 `swift-java.config` 文件来配置 SwiftJava 工具。

## 概述

`swift-java.config` 文件与每个需要 swift-java 代码生成的 target 放在一起。它用于选择工具模式、设置输出路径，并控制各个模式的过滤器。下面先介绍文件的布局，然后列出所有支持的键。

### swift-java.config 文件

你可以参考 `SwiftJavaConfigurationShared/Configuration` 结构体，了解支持的选项。

配置文件中的配置可能会被显式的命令行参数覆盖或补充，关于其行为的详细信息，请参阅选项文档。

### 注释

配置是一个 JSON 5 文件，它允许使用 `//` 和 `/* */` 注释等特性，因此你可以随意添加行注释，说明配置中某些设置的理由。

### 支持的配置选项

<!--   DO NOT EDIT TEXT INSIDE THE SWIFT_JAVA_CONFIG_DOCS BLOCK     -->
<!--   Run `swift run generate-config-docs` to re-generate          -->
<!-- SWIFT_JAVA_CONFIG_DOCS:START -->

### 通用

#### logLevel

- **类型**：`LogLevel?`

swift-java 打印日志消息的最低日志级别。

**取值**：

- `trace`
- `debug`
- `info`
- `notice`
- `warning`
- `error`
- `critical`

---

### jextract

#### javaPackage

- **类型**：`String?`

生成的 Java 代码应当输出到的 Java 包。

jextract 要求 Java 包名不能为空。不支持未命名包或默认包。

示例：
```swift
"com.example.mypackage"
```

---

#### swiftModule

- **类型**：`String?`

生成的 Swift 类型所在的 Swift 模块的名称。

---

#### nativeLibraryName

- **类型**：`String?`

在运行时通过 `System.loadLibrary()` 加载的原生库的名称。未设置时默认为 Swift 模块名。当动态库产品的名称与所导出的模块名称不同时（例如，模块是 `MyLibrary`，而 dylib 是 `MyLibrarySwiftJava` 或其他名称），请使用此选项。

---

#### overrideStaticBlockLibraryLoading

- **类型**：`[String]?`

不为 nil 时，覆盖生成的 Java 类中 `static {}` / `initializeLibs()` 代码块里输出的库加载语句。每个字符串都会作为一条 Java 语句原样输出。

为 `nil`（默认值）时，会输出标准的加载调用。设置为空数组 `[]` 时，完全不会输出任何库加载代码。

---

#### inputSwiftDirectory

- **类型**：`String?`

包含需要提取为 Java 绑定的 Swift 文件的目录（jextract 模式）。必须与 `outputSwiftDirectory` 和 `outputJavaDirectory` 搭配使用。

---

#### outputSwiftDirectory

- **类型**：`String?`

生成的 Swift 文件应当写入的目录。通常用于 jextract 模式。

---

#### outputJavaDirectory

- **类型**：`String?`

生成的 Java 文件应当写入的目录。通常用于 jextract 模式。

---

#### maxVariadicOverloads

- **类型**：`Int?`
- **默认值**：`3`

为带有可变参数的函数生成的重载的最大数量。遇到可变参数 `T...` 时，生成器最多会生成 `maxVariadicOverloads` 个不同的重载，而不是直接失败。

示例：
```swift
func concat(s: String...) -> String
```
结果为：
```java
// Java
String concat() -> String
String concat(s0: String, s1: String) -> String
String concat(s0: String, s1: String, s2: String) -> String
```

这样做的原因是 Swift 无法把数组「展开」传入 `...` 参数，因此我们无法跨越原生边界传递任意数量的可变参数。

---

#### mode

- **类型**：`JExtractGenerationMode?`
- **默认值**：`ffm`

决定 `jextract` 的源代码生成模式：使用 JNI 还是 FFM。

**取值**：

- `ffm` - Foreign Value and Memory API
- `jni` - Java Native Interface

---

#### writeEmptyFiles

- **类型**：`Bool?`
- **默认值**：`false`

某些构建系统要求在「预期」有输出时输出确实存在，即使它是空的。JExtractSwiftPlugin 构建插件会使用此选项，除此之外通常不需要。

---

#### minimumInputAccessLevelMode

- **类型**：`AccessLevelMode?`
- **默认值**：`public`

应当提取的 Swift 声明的最低访问级别，默认为 `public`。

**取值**：

- `public`
- `package`
- `internal`

---

#### memoryManagementMode

- **类型**：`JExtractMemoryManagementMode?`
- **默认值**：`explicit`

生成的代码所使用的内存管理模式。默认情况下，用户必须为所有需要 `SwiftArena` 的调用显式提供它。选择 `allowGlobalAutomatic` 后，用户可以省略这个参数，此时会使用一个基于 GC 的全局 arena。

**取值**：

- `explicit` - 强制用户为所有需要 `SwiftArena` 的调用显式提供它。
- `allowGlobalAutomatic` - 既支持显式的 `SwiftArena`，也提供一个默认的全局自动 `SwiftArena`，它会在 GC 决定时释放内存。

---

#### asyncFuncMode

- **类型**：`JExtractAsyncFuncMode?`
- **默认值**：`completableFuture`

提取 Swift 异步函数时使用的模式。默认情况下，异步方法会被提取为返回 `CompletableFuture` 的 Java 函数。

**取值**：

- `completableFuture` - 将 Swift `async` API 提取为返回 `CompletableFuture` 的 Java 函数。
- `legacyFuture` - 将 Swift `async` API 提取为返回 `Future` 的 Java 函数。

---

#### javaSourceLevel

- **类型**：`JavaSourceLevel?`
- **默认值**：`22`

生成 Java 代码时所针对的 Java 源代码级别。

**取值**：

- `17`
- `18`
- `21`
- `22`
- `24`
- `25`

---

#### enableJavaCallbacks

- **类型**：`Bool?`
- **默认值**：`false`

启用此模式后，JExtract 会生成允许你用 Java 类实现 Swift 协议的 Java 代码。此功能需要禁用 SwiftPM 沙盒，并且仅在 `jni` 模式下受支持。

---

#### generatedJavaSourcesListFileOutput

- **类型**：`String?`

如果指定了此选项，JExtract 会将所有生成的 Java 源文件的路径列表输出到这个文件中。

---

#### singleType

- **类型**：`String?`

如果设置了此选项，则只为这一个 Swift 类型名生成绑定

---

#### linkerExportListOutput

- **类型**：`String?`

如果设置了此选项，JExtract（JNI 模式）会将一个链接器版本脚本写入此路径，其中将所有生成的 JNI `@_cdecl` 入口点符号列为全局导出，并用 `local: *` 隐藏其他所有内容。通过 `-Xlinker --version-script=<path>` 将这个文件传给链接器，即可在最终的共享库中精确地消除未使用的 Swift 死代码。

---

#### swiftFilterInclude

- **类型**：`[String]?`

在 jextract 期间，只包含与这些模式匹配的 Swift 源文件或类型。

文件路径模式（包含 `/`，或以 `.swift` / `.swiftinterface` 结尾）：与相对文件路径进行匹配。支持 `*` 和 `**` 通配符。示例：`Models/**`、`**/User.swift`、`MyType.swift`。

类型名模式（包含 `.`）：与以点分隔的嵌套类型路径进行匹配（例如 `Outer.Inner`、`Outer.**`、`**.User`、`Logger.Internal*`）。限定名称**不**包含模块前缀。

`.` 是分隔符。`::` 是 Swift 为模块消歧义保留的（SE-0491），这些过滤器**不**使用它。

普通名称（不含分隔符）两者都匹配：既可以匹配不带 `.swift` 的文件名，也可以匹配类型名的顶层部分

---

#### swiftFilterExclude

- **类型**：`[String]?`

在 jextract 期间，排除与这些模式匹配的 Swift 源文件或类型。模式语法与 `swiftFilterInclude` 相同

---

#### importedModuleStubs

- **类型**：`[String: [String]]?`

为 jextract 工具无法获取源代码的导入模块提供的桩类型声明。以模块名为键，值为 Swift 声明字符串组成的数组，这些声明会被当作属于该模块来解析。

示例：
```json
{
  "importedModuleStubs": {
    "ExternalModule": [
      "public enum Outer {}",
      "public struct Config {}"
    ]
  }
}
```

---

#### specialize

- **类型**：`[String: SpecializationConfigEntry]?`

强制对泛型类型进行特化，并将其映射到一个特定的、面向 Java 的生成名称。这样就可以生成只能与某个特定绑定泛型实参一起使用的泛型特化，而不必使用通常的泛型机制。当某个泛型类型实际上只适合与某个特定类型一起使用时，这有时会很有用。

生成特化时会考虑将泛型绑定到该类型的 Swift 扩展。例如，如果 Swift 中声明了 `extension ... where T == Fish`，那么在生成的 Java 源代码中，`Box<T>` 类型会自动获得 `T == Fish` 特有的方法：

```swift
struct Box<T> {}
extension Box where T == Fish {
  func feedFish()
}
```

当按如下方式配置时：

```json
{
  "specialize": {
    "FishBox": {
      "base": "Box",
      "typeArgs": {"Element": "Fish"}
    },
    "ToolBox": {
      "base": "Box",
      "typeArgs": {"Element": "Tool"}
    }
  }
}
```

生成的 Java 代码中，`FishBox` Java 类型上会带有生成的 `feedFish()` 方法：

```java
FishBox box = ...;
box.feedFish(); // type-safe generated specialized function
```

也可以通过在 Swift 源代码中声明类型别名来触发这种特化：

```swift
typealias FishBox = Box<Fish>
```

因此，这个配置选项主要面向这样的情况：你无法控制要为其生成包装代码的源代码。

**`SpecializationConfigEntry`:**

用于将泛型类型特化为具体 Java 类的配置条目。字典的键是面向 Java 的名称；这个条目提供基础类型以及类型实参的映射。

- `base`: `String` - 基础 Swift 类型名（例如 "Box"）
- `typeArgs`: `[String: String]` - 从泛型参数名到具体类型的映射（例如 {"Element": "Fish"}）

---

#### staticBuildConfigurationFile

- **类型**：`String?`

如果设置了此选项，就使用这个 JSON 文件作为 jextract 的静态构建配置。这让用户可以为 #if 的解析提供自定义的 StaticBuildConfiguration。

你可以使用 Swift 编译器本身为特定的目标三元组生成这样一个文件：

```
swift frontend -print-static-build-config -target <triple> > static-build-config.json
```

示例：

该配置选项的值是一个路径，指向按上述方式生成的文件，其结构与下面类似：

```json
{
  "attributes": [],
  "compilerVersion": {
    "components": [6, 3]
  },
  "customConditions": [
    "DEBUG"
  ],
  "endianness": "little",
  "features": [],
  "languageMode": {
    "components": [5, 10]
  },
  "targetArchitectures": [],
  "targetAtomicBitWidths": [],
  "targetEnvironments": [],
  "targetOSs": [],
  "targetObjectFileFormats": [],
  "targetPointerAuthenticationSchemes": [],
  "targetPointerBitWidth": 64,
  "targetRuntimes": []
}
```

---

### wrap-java

#### classpath

- **类型**：`String?`

需要传给 swift-java 工具的 Java 类路径。

---

#### classes

- **类型**：`[String: String]?`
- **默认值**：空字典（`[:]`）

需要转换为 Swift 的 Java 类。键是规范的 Java 类名（例如 java.util.ArrayList），值是对应的 Swift 名称（例如 JavaArrayList）。

示例：
```json
{
  "classes": {
    "java.util.ArrayList": "JavaArrayList",
    "java.util.HashMap": "JavaHashMap"
  }
}
```

---

#### extendClasses

- **类型**：`[JavaFullyQualifiedTypeName]?`

其 Swift 包装类型归属于另一个模块、但本模块应当为其生成扩展的 Java 类。

---

#### sourceCompatibility

- **类型**：`JavaVersion?`

针对指定的 Java SE 版本进行编译。

`JavaVersion` 是一个标识 Java SE 版本的整数，形式与 `javaSourceLevel` 相同。支持的值：

- `17`
- `18`
- `21`
- `22`
- `24`
- `25`

---

#### targetCompatibility

- **类型**：`JavaVersion?`

生成适用于指定 Java SE 版本的类文件。

`JavaVersion` 是一个标识 Java SE 版本的整数，形式与 `javaSourceLevel` 相同。支持的值：

- `17`
- `18`
- `21`
- `22`
- `24`
- `25`

---

#### javaFilterInclude

- **类型**：`[String]?`

如果设置了此选项，则按包前缀过滤输入的 Java 类型

---

#### javaFilterExclude

- **类型**：`[String]?`

按包前缀或精确匹配排除输入的 Java 类型

---

#### singleSwiftFileOutput

- **类型**：`String?`

如果设置了此选项，则将所有生成的代码放在这一个 Swift 文件中，而不是每个类一个文件。

---

### dependencies

#### dependencies

- **类型**：`[JavaDependencyDescriptor]?`

需要为这个 target 获取的 Java 依赖。

**`JavaDependencyDescriptor`:**

表示一个 Maven 风格的 Java 依赖。

在 JSON 中编码为单个 `groupID:artifactID:version` 坐标字符串（Gradle 风格的写法），而不是带键的对象。

示例：
```json
{
  "dependencies": [
    "com.google.code.gson:gson:2.10.1"
  ]
}
```

- `groupID`: `String`
- `artifactID`: `String`
- `version`: `String`

---

#### mavenRepositories

- **类型**：`[MavenRepositoryDescriptor]?`

解析依赖时使用的自定义 Maven 仓库。如果未设置，则默认为 mavenCentral()。

**`MavenRepositoryDescriptor`:**

描述用于依赖解析的 Maven 风格仓库。

支持的类型基于 https://docs.gradle.org/current/userguide/supported_repository_types.html：
- `maven(url:artifactUrls:)` - 位于给定 URL 的自定义 Maven 仓库
- `mavenCentral` - Maven Central 仓库
- `mavenLocal(includeGroups:)` - 本地 Maven 缓存（~/.m2/repository）
- `google` - Google 的 Maven 仓库

示例：
```json
{
  "mavenRepositories": [
    { "type": "mavenCentral" },
    { "type": "maven", "url": "https://repo.example.com/maven2" },
    { "type": "mavenLocal", "includeGroups": ["com.example"] },
    { "type": "google" }
  ]
}
```


---

<!-- SWIFT_JAVA_CONFIG_DOCS:END -->