# 诊断组

<!-- This file is auto-generated via `swift swift/utils/generate-doc-index.swift` -->

各种编译器诊断的详细说明。


## 概述

诊断组将若干条诊断归集到一个共同的组名之下。这样既可以提供额外的文档来帮助解释相关的语言概念，也能够更精确地控制警告的行为（当该组包含警告时）：
- `-Werror <group>`：将指定组中的警告升级为错误
- `-Wwarning <group>`：表示指定组中的警告应当保持为警告，即使它们之前已被升级为错误

举一个具体的例子，要将已弃用声明警告升级为错误：
```sh
-Werror DeprecatedDeclaration
```

或者，将除已弃用声明之外的所有警告升级为错误：
```sh
-warnings-as-errors -Wwarning DeprecatedDeclaration
```

## 包含警告的组
- <doc:add-preconcurrency-import>
- <doc:always-available-domain>
- <doc:trailing-closure-matching>
- <doc:compilation-caching>
- <doc:string-interpolation-conformance>
- <doc:deprecated-declaration>
- <doc:implementation-only-deprecated>
- <doc:dynamic-exclusivity>
- <doc:embedded-restrictions>
- <doc:existential-type>
- <doc:explicit-sendable-annotations>
- <doc:preconcurrency-import>
- <doc:foreign-reference-type>
- <doc:return-type-implicit-copy>
- <doc:implicit-strong-capture>
- <doc:clang-declaration-import>
- <doc:inconsistent-import-access>
- <doc:isolated-conformances>
- <doc:error-in-future-swift-version>
- <doc:old-suppressed-associatedtypes>
- <doc:module-version-missing>
- <doc:module-self-import>
- <doc:oslog>
- <doc:option-obsoleted-by-module-selectors>
- <doc:result-builder-methods>
- <doc:spi-import-ignored>
- <doc:semantic-copies>
- <doc:strict-language-features>
- <doc:strict-memory-safety>
- <doc:unavailable-sendable-conformance>
- <doc:unknown-warning-group>
- <doc:unnecessary-effect-marker>
- <doc:unnecessary-unsafe>
- <doc:unsupported-scoped-import>
- <doc:untyped-throws>
- <doc:unused-import-access>
- <doc:no-use-throwing-unstructured-task>
- <doc:no-usage>
- <doc:use-any-apple-os-availability>
- <doc:useless-availability-check>
- <doc:useless-conditional-statement>
- <doc:variable-never-mutated>


## Topics
- <doc:dynamic-callable-requirements>
- <doc:add-preconcurrency-import>
- <doc:always-available-domain>
- <doc:trailing-closure-matching>
- <doc:actor-isolated-mutating-async>
- <doc:actor-isolated-call>
- <doc:sendable-closure-captures>
- <doc:compilation-caching>
- <doc:string-interpolation-conformance>
- <doc:conversion-from-isolated-any-to-synchronous>
- <doc:deprecated-declaration>
- <doc:implementation-only-deprecated>
- <doc:dynamic-exclusivity>
- <doc:embedded-restrictions>
- <doc:existential-type>
- <doc:explicit-sendable-annotations>
- <doc:preconcurrency-import>
- <doc:foreign-reference-type>
- <doc:getting-non-sendable-values-out-of-actors>
- <doc:return-type-implicit-copy>
- <doc:implicit-strong-capture>
- <doc:clang-declaration-import>
- <doc:inconsistent-import-access>
- <doc:isolated-conformances>
- <doc:error-in-future-swift-version>
- <doc:old-suppressed-associatedtypes>
- <doc:missing-module-on-known-paths>
- <doc:module-version-missing>
- <doc:module-not-testable>
- <doc:module-self-import>
- <doc:multiple-inheritance>
- <doc:nominal-types>
- <doc:non-sendable-types-and-objective-c-interoperability>
- <doc:non-sendable-values-in-async-conformances-and-overrides>
- <doc:oslog>
- <doc:option-obsoleted-by-module-selectors>
- <doc:exclusivity-violation>
- <doc:performance-hints>
- <doc:property-wrapper-requirements>
- <doc:conformance-isolation>
- <doc:protocol-type-non-conformance>
- <doc:result-builder-methods>
- <doc:spi-import-ignored>
- <doc:semantic-copies>
- <doc:sendable-metatypes>
- <doc:sending-closure-risks-data-race>
- <doc:sending-risks-data-race>
- <doc:strict-language-features>
- <doc:strict-memory-safety>
- <doc:temporary-pointers>
- <doc:non-sendable-superclass>
- <doc:unavailable-sendable-conformance>
- <doc:opaque-type-inference>
- <doc:unknown-warning-group>
- <doc:unnecessary-effect-marker>
- <doc:unnecessary-unsafe>
- <doc:availability-unrecognized-name>
- <doc:mutable-global-variable>
- <doc:unsupported-scoped-import>
- <doc:untyped-throws>
- <doc:unused-import-access>
- <doc:no-use-throwing-unstructured-task>
- <doc:no-usage>
- <doc:use-any-apple-os-availability>
- <doc:useless-availability-check>
- <doc:useless-conditional-statement>
- <doc:existential-member-access-limitations>
- <doc:variable-never-mutated>
