# ``APIGuidelines``

通过有效的命名和一致的约定，设计在使用时优先保证清晰性的 Swift API。

@Metadata {
    @DisplayName("API 设计指南")
}

## 概述

在编写 Swift 代码时，清晰一致的开发者体验很大程度上取决于 API 中出现的命名和惯用法。这些设计指南说明了如何确保你的代码能够融入更大的 Swift 生态系统。

* **使用时的清晰性**是你最重要的目标。方法和属性等实体只声明一次，却会被*反复使用*。设计 API 时要让这些使用清晰而简洁。在评估设计时，仅阅读声明往往是不够的；一定要检查使用场景，确保它在上下文中看起来清晰。

* **清晰比简短更重要**。虽然 Swift 代码可以很紧凑，但让代码尽可能短、字符尽可能少*并不是目标*。Swift 代码中出现的简洁性，是强大的类型系统和能够自然减少样板代码的特性所带来的副作用。

* 为每个声明**编写文档注释**。编写文档时获得的见解可能会对你的设计产生深远的影响，所以不要推迟这项工作。

> Warning: 如果你很难用简单的语言描述你的 API 的功能，那么**你可能设计了错误的 API**。

## Topics

### 基本原则

- <doc:documentation-comments>

### 命名——促进清晰的使用

- <doc:avoid-ambiguity>
- <doc:omit-needless-words>
- <doc:name-according-to-roles>
- <doc:weak-type-information>

### 命名——追求流畅的使用

- <doc:grammatical-phrases>
- <doc:factory-methods>
- <doc:initializer-first-arguments>
- <doc:side-effect-naming>
- <doc:boolean-assertions>
- <doc:protocol-nouns>
- <doc:protocol-capability-suffixes>
- <doc:noun-names>

### 命名——正确使用术语

- <doc:avoid-obscure-terms>
- <doc:established-meaning>
- <doc:avoid-abbreviations>
- <doc:embrace-precedent>

### 约定——一般约定

- <doc:computed-property-complexity>
- <doc:methods-over-free-functions>
- <doc:case-conventions>
- <doc:shared-base-names>

### 约定——参数

- <doc:parameter-names-for-documentation>
- <doc:defaulted-parameters>
- <doc:default-parameter-order>
- <doc:prefer-fileid>

### 约定——实参标签

- <doc:indistinguishable-arguments>
- <doc:value-preserving-conversions>
- <doc:prepositional-phrase-labels>
- <doc:grammatical-phrase-arguments>
- <doc:label-other-arguments>

### 特别说明

- <doc:tuple-and-closure-labels>
- <doc:unconstrained-polymorphism>
