# 生成软件物料清单（SBOM）

使用 SBOM 文档创建组件和依赖的清单。

## 概述

Swift 包管理器可以为 Swift 包和产品生成软件物料清单（SBOM）文档。

Swift 包管理器目前支持两种 SBOM 格式：CycloneDX 和 SPDX。

可以使用带有 SBOM 标志的 [`swift build`](doc:SwiftBuild) 命令，或者专门的 [`swift package generate-sbom`](doc:PackageGenerateSBOM) 子命令来生成 SBOM。

### 使用 build 命令生成 SBOM

使用 `swift build` 命令编译项目并生成 SBOM。同时使用 `--sbom-spec` 和 `--target` 标志会导致错误。

通过 Swift Build 构建后端生成 SBOM 时，会将构建时的条件考虑在内。
```bash
swift build --build-system swiftbuild --sbom-spec cyclonedx
swift build --build-system swiftbuild --sbom-spec spdx
swift build --build-system swiftbuild --sbom-spec cyclonedx --sbom-spec spdx
```
以下示例在不使用 Swift Build 构建后端的情况下生成 SBOM。不使用 Swift Build 生成的 SBOM 可能并不完全准确，因为构建时的条件不会应用到这些 SBOM 上。
```bash
swift build --build-system native --sbom-spec cyclonedx
swift build --build-system native --sbom-spec spdx
swift build --build-system native --sbom-spec cyclonedx --sbom-spec spdx
```
### 使用 package 命令生成 SBOM

[`swift package generate-sbom`](doc:PackageGenerateSBOM) 无需构建即可生成 SBOM。由于不会应用构建时的条件，这种 SBOM 不如使用 `swift build --build-system swiftbuild` 生成的 SBOM 准确。

要获得最高的准确性，请使用 `swift build --build-system swiftbuild` 命令生成 SBOM。

如果不指定 `--sbom-spec`，则会生成 Swift 包管理器支持的所有 SBOM 规范。
```bash
swift package generate-sbom --sbom-spec cyclonedx
swift package generate-sbom --sbom-spec spdx
swift package generate-sbom --sbom-spec cyclonedx --sbom-spec spdx
swift package generate-sbom
```
### 配置其他标志

以下标志同时适用于 `swift build` 和 `swift package generate-sbom`：

#### 为单个产品生成 SBOM

使用 `--product` 标志为包中的特定产品生成 SBOM。
```bash
swift build --build-system swiftbuild --product MyProduct --sbom-spec cyclonedx
swift package generate-sbom --product MyProduct --sbom-spec spdx
```
#### 过滤 SBOM 内容

使用 `--sbom-filter <type>` 按包或产品过滤 SBOM。默认情况下，SBOM 同时包含包和产品。无论应用了哪种过滤器，Swift 包管理器始终会包含主组件。
```bash
swift build --build-system swiftbuild --sbom-spec cyclonedx --sbom-filter package
swift package generate-sbom --sbom-spec spdx --sbom-filter product
```
#### 将 SBOM 输出到自定义目录

默认情况下，Swift 包管理器会将生成的 SBOM 放在 `<build_output>/sboms` 中。使用 `--sbom-output-dir` 可以为生成的 SBOM 指定其他目录。
```bash
swift build --build-system swiftbuild --sbom-spec cyclonedx --sbom-output-dir <path>
swift package generate-sbom --sbom-spec spdx --sbom-output-dir <path>
```
#### 将 SBOM 生成错误降级为警告

默认情况下，如果 SBOM 生成失败，`build` 或 `package` 命令也会失败。`--sbom-warning-only` 标志会将所有 SBOM 生成错误转换为警告。
```bash
swift build --build-system swiftbuild --sbom-spec cyclonedx --sbom-warning-only
swift package generate-sbom --sbom-spec spdx --sbom-warning-only
```
### 配置环境变量

可以在运行 `swift build` 或 `swift package generate-sbom` 之前设置环境变量，以触发和配置 SBOM 的生成。如果你使用了命令行标志，它们的优先级高于环境变量。

可以配置以下环境变量：

- `SWIFTPM_BUILD_SBOM_SPEC`
- `SWIFTPM_BUILD_SBOM_OUTPUT_DIR`
- `SWIFTPM_BUILD_SBOM_FILTER`
- `SWIFTPM_BUILD_SBOM_WARNING_ONLY`
```bash
SWIFTPM_BUILD_SBOM_SPEC=cyclonedx,spdx swift build --build-system swiftbuild
SWIFTPM_BUILD_SBOM_SPEC=cyclonedx swift package generate-sbom
```
使用 `swift build` 和环境变量生成 SBOM 时，当且仅当设置了 `SWIFTPM_BUILD_SBOM_SPEC`，`swift build` 才会生成 SBOM。
