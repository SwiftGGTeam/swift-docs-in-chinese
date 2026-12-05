# artifact bundle 故障排除

诊断并修复创建或使用 artifact bundle 时的常见问题。

## 概述

大多数 artifact bundle 问题都来自以下四个方面之一：归档文件、清单、平台匹配或模块映射。本文列出了每种情况下你会看到的症状，以及如何确认原因。有关清单的结构，请阅读 <doc:ArtifactBundleReference>。

## 归档文件错误

### 错误：“invalid archive returned from”

Swift 包管理器会在计算校验和之前验证下载的归档文件。如果验证失败，它会报告类似下面的错误：

```
error: invalid archive returned from 'https://example.com/MyLibrary.artifactbundle.zip' which is required by binary target 'MyLibrary'
```

**原因**：下载的文件不是有效的归档文件。常见原因包括 URL 错误、发布版本需要认证，或者下载返回的是 HTML 错误页面。

**解决方法**：自己下载该文件并检查：

```bash
curl -L -o MyLibrary.artifactbundle.zip "https://example.com/MyLibrary.artifactbundle.zip"
unzip -l MyLibrary.artifactbundle.zip
```

如果 `unzip` 无法读取该文件，请修正 URL 或发布版本的访问设置。

### 检查归档文件的结构

将 `.artifactbundle` 目录放在归档文件的顶层：

```
MyLibrary.artifactbundle.zip
└── MyLibrary.artifactbundle/
    ├── info.json
    └── ...
```

Swift 包管理器也接受多出一层顶层目录的归档文件，例如 `build/MyLibrary.artifactbundle/`。它会在解压归档文件时移除这一层目录。有多个顶层目录的归档文件则不会得到这种处理。

要在正确的位置创建归档文件，请在包含该 bundle 的目录中运行 `zip`：

```bash
cd /path/to/parent
zip -r MyLibrary.artifactbundle.zip MyLibrary.artifactbundle/
unzip -l MyLibrary.artifactbundle.zip
```

## 平台错误

### 警告：“did not contain a matching variant”

如果 bundle 中没有任何变体与你要构建的平台匹配，Swift 包管理器会跳过该 artifact。Swift Build 构建系统会报告类似下面的警告：

```
warning: /path/to/MyLibrary.artifactbundle ignoring 'MyLibrary' because the artifact bundle did not contain a matching variant
```

问题并不止于这条警告。构建会在缺少该库的情况下继续进行，随后因找不到头文件或无法解析模块而失败：

```
error: 'mylibrary.h' file not found
error: unable to resolve module dependency: 'MyLibrary'
```

**原因**：没有任何变体列出与本次构建匹配的三元组。

**解决方法**：

1. 找出你要构建的目标三元组：

   ```bash
   swift -print-target-info | jq -r '.target.triple'
   ```

2. 列出清单中的三元组：

   ```bash
   jq '.artifacts[].variants[].supportedTriples' MyLibrary.artifactbundle/info.json
   ```

3. 为缺失的平台添加一个变体，或者将该三元组添加到已有的变体中。

Swift 包管理器在比较三元组时会忽略操作系统版本。`arm64-apple-macosx` 的变体可以匹配 `arm64-apple-macosx15.0` 的构建。

### 缺少 `supportedTriples` 时出现错误：“not a mach-o file”或“file not found”

省略了 `supportedTriples` 的静态库变体不会匹配任何平台，而且 Swift 包管理器不会对此发出警告。具体症状取决于所用的构建系统：

- 使用 Swift Build 构建系统时，链接器可能会在处理其他平台的归档文件时失败：

  ```
  ld: archive member '/' not a mach-o file in '.../MyLibrary.artifactbundle/mylib/libMyLib-linux-x86_64.a'
  ```

- 使用原生构建系统时，构建会在遇到该库提供的第一个头文件时失败：

  ```
  fatal error: 'mylibrary.h' file not found
  ```

**解决方法**：为每个变体添加 `supportedTriples`。

### 错误：“version `GLIBC_X.XX` not found”

```
./myapp: /lib/x86_64-linux-gnu/libc.so.6: version `GLIBC_2.34' not found
```

**原因**：你构建该库所用系统的 glibc 版本比运行程序的系统更新。

**解决方法**：在使用你想支持的最旧 glibc 版本的环境中重新构建该库。使用较旧 Linux 发行版的容器镜像是一种实现方式。

要查看你的库需要哪些 glibc 版本，可以列出它的符号：

```bash
objdump -T libmylib.a | grep GLIBC_
```

## 校验和错误

### 错误：“checksum of downloaded artifact does not match”

```
error: checksum of downloaded artifact of binary target 'MyLibrary' (abc123...) does not match checksum specified by the manifest (def456...)
```

**原因**：`Package.swift` 中的校验和与该 URL 上的归档文件不匹配。这通常发生在你上传了重新构建的归档文件，却没有更新清单的时候。

**解决方法**：计算你所上传归档文件的校验和，并更新 `Package.swift`：

```bash
swift package compute-checksum MyLibrary.artifactbundle.zip
```

```swift
.binaryTarget(
    name: "MyLibrary",
    url: "https://github.com/org/repo/releases/download/v1.0.0/MyLibrary.artifactbundle.zip",
    checksum: "<new-checksum>"
)
```

## 链接错误

### 链接时出现错误：“Undefined symbols”

```
error: Undefined symbols for architecture arm64:
  "_OPENSSL_init_ssl", referenced from:
      _my_function in libMyLib.a
```

**原因**：该静态库依赖另一个库中的代码，而这些代码不在 bundle 中。

**解决方法**：检查该库期望由其他代码提供哪些符号：

```bash
nm -u libmylib.a
```

来自系统库的符号没有问题。如果有来自第三方库的符号，就意味着你需要将这些代码包含到你的静态库中，或者将另一个库添加到你的 bundle 中。

## 模块和导入错误

### 错误：“No such module”

```
error: no such module 'MyLibrary'
```

**原因**：模块映射中的模块名与 Swift `import` 语句中的名称不匹配。

**解决方法**：检查模块映射中的模块声明：

```bash
cat MyLibrary.artifactbundle/include/module.modulemap
```

`module` 后面的名称就是 Swift 代码要导入的名称。同时确认清单中的 `moduleMapPath` 指向这个文件，并且 `headerPaths` 列出了存放头文件的目录。要了解更多信息，请阅读 <doc:DebuggingModuleMaps>。

## 缓存问题

### 对 bundle 的修改未生效

Swift 包管理器会缓存下载的 artifact。如果你在同一个 URL 上重新发布 bundle，构建可能会继续使用旧的副本。

请按顺序执行以下步骤，问题解决后即可停止：

```bash
# Remove build products, and keep downloaded artifacts
swift package clean

# Reset the package's state, including checked-out dependencies
swift package reset

# Re-resolve and re-download dependencies
swift package update
```

如果这些都不起作用，请删除共享缓存。在 macOS 上，它位于 `~/Library/Caches/org.swift.swiftpm`：

```bash
rm -rf ~/Library/Caches/org.swift.swiftpm
rm -rf .build
swift package resolve
```

更好的做法是，每次修改都以新的版本和 URL 发布，这样校验和与 URL 始终保持一致。

## 验证 bundle

### 检查 bundle 的结构

```bash
tree MyLibrary.artifactbundle
```

静态库 bundle 的结构如下：

```
MyLibrary.artifactbundle/
├── info.json
├── mylib/
│   └── *.a files
└── include/
    ├── *.h files
    └── module.modulemap
```

### 检查清单

```bash
# Confirm the file is valid JSON
jq . MyLibrary.artifactbundle/info.json

# Show the schema version and the artifact names
jq '.schemaVersion' MyLibrary.artifactbundle/info.json
jq '.artifacts | keys' MyLibrary.artifactbundle/info.json
```

### 检查静态库中的符号

```bash
# List the exported symbols
nm -g MyLibrary.artifactbundle/mylib/libMyLib-linux-x86_64.a

# List the undefined symbols
nm -u MyLibrary.artifactbundle/mylib/libMyLib-linux-x86_64.a
```

### 在包中测试 bundle

创建一个通过路径依赖该 bundle 的包：

```swift
// Package.swift
let package = Package(
    name: "ArtifactTest",
    targets: [
        .binaryTarget(
            name: "MyLibrary",
            path: "../MyLibrary.artifactbundle"
        ),
        .executableTarget(
            name: "Test",
            dependencies: ["MyLibrary"]
        )
    ]
)
```

```swift
// Sources/Test/main.swift
import MyLibrary

let result = myLibraryFunction()
print("Result: \(result)")
```

在你支持的每个平台上构建并运行它：

```bash
swift build
swift run Test
```

## See Also

- <doc:ArtifactBundleReference>
- <doc:ModuleMaps>
- <doc:DebuggingModuleMaps>
