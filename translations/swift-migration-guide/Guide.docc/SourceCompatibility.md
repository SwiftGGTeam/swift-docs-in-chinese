# 源码兼容性

概览可能出现的源码兼容性问题。

Swift 6 包含了一些可能影响源码兼容性的演进提案。在 Swift 5 语言模式下，这些提案都需要主动选择启用。

> Note: 关于上一个版本的迁移指南，请参阅[迁移到 Swift 5][swift5]。

[swift5]: https://swift.swiftgg.team/migration-guide-swift5/

## 处理未来的枚举成员

[SE-0192][]: `NonfrozenEnumExhaustivity`

缺少必需的 `@unknown default` 已从警告变为错误。

[SE-0192]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0192-non-exhaustive-enums.md

## 简洁的魔法文件名

[SE-0274][]: `ConciseMagicFile`

特殊表达式 `#file` 已改为一个人类可读的字符串，其中包含文件名和模块名。

[SE-0274]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0274-magic-file.md

## 尾随闭包的前向扫描匹配

[SE-0286][]: `ForwardTrailingClosures`

可能会影响涉及多个带默认值的闭包参数的代码。

[SE-0286]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0286-forward-scan-trailing-closures.md

## 渐进式迁移到并发检查

[SE-0337][]: `StrictConcurrency`

会对任何存在数据竞争风险的代码报错。

[SE-0337]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0337-support-incremental-migration-to-concurrency-checking.md

> Note: 此特性还会隐式启用 [`IsolatedDefaultValues`](#隔离的默认值表达式)、[`GlobalConcurrency`](#全局变量的严格并发检查)和 [`RegionBasedIsolation`](#基于区域的隔离)。

## 隐式打开的存在类型

[SE-0352][]: `ImplicitOpenExistentials`

可能会影响同时涉及存在类型和泛型类型的函数的重载决议。

[SE-0352]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0352-implicit-open-existentials.md

## 正则表达式字面量

[SE-0354][]: `BareSlashRegexLiterals`

可能会影响以前使用单独斜杠的代码的解析。

[SE-0354]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0354-regex-literals.md

## 弃用 @UIApplicationMain 和 @NSApplicationMain

[SE-0383][]: `DeprecateApplicationMain`

会对任何尚未迁移到使用 `@main` 的代码报错。

[SE-0383]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0383-deprecate-uiapplicationmain-and-nsapplicationmain.md

## 导入前向声明的 Objective-C 接口和协议

[SE-0384][]: `ImportObjcForwardDeclarations`

会暴露以前不可见的类型，这些类型可能与现有源码冲突。

[SE-0384]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0384-importing-forward-declared-objc-interfaces-and-protocols.md

## 移除由属性包装器引起的 actor 隔离推断

[SE-0401][]: `DisableOutwardActorInference`

可能会改变某个类型及其成员被推断出的隔离。

[SE-0401]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0401-remove-property-wrapper-isolation.md

## 隔离的默认值表达式

[SE-0411][]: `IsolatedDefaultValues`

会对存在数据竞争风险的代码报错。

[SE-0411]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0411-isolated-default-values.md

## 全局变量的严格并发检查

[SE-0412][]: `GlobalConcurrency`

会对存在数据竞争风险的代码报错。

[SE-0412]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0412-strict-concurrency-for-global-variables.md

## 基于区域的隔离

[SE-0414][]: `RegionBasedIsolation`

增加了对 `Actor.assumeIsolated` 函数的约束。

[SE-0414]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0414-region-based-isolation.md

## 为方法和键路径字面量推断 `Sendable`

[SE-0418][]: `InferSendableFromCaptures`

可能会影响仅在可发送性上有所不同的函数的重载决议。

[SE-0418]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0418-inferring-sendable-for-methods.md

## 在非严格并发上下文中强制执行动态 actor 隔离

[SE-0423][]: `DynamicActorIsolation`

引入了新的断言，如果运行时的隔离与预期不符，可能会影响现有代码。

[SE-0423]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0423-dynamic-actor-isolation.md

## 全局 actor 隔离类型的易用性

[SE-0434][]: `GlobalActorIsolatedTypesUsability`

可能会影响那些被全局隔离但不是 `@Sendable` 的函数的类型推断和重载决议。

[SE-0434]: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0434-global-actor-isolated-types-usability.md
