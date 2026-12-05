# 术语表

翻译时请保持以下用词一致。与《Swift 编程语言》中文版（doc.swiftgg.team）一致的术语，以该书为准。

## 通用

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| you | 你 | 不用「您」 |
| Swift Package Manager / SwiftPM | Swift 包管理器 / SwiftPM | |
| package | 包 | Swift.org 站点导航中写作「软件包」 |
| manifest (`Package.swift`) | 清单 | |
| target | target | 不译 |
| product | 产品 | |
| dependency | 依赖 | |
| module | 模块 | |
| module map | 模块映射 | |
| resource | 资源 | |
| toolchain | 工具链 | |
| tools version | 工具版本 | |
| Swift SDK | Swift SDK | 不译 |
| cross-compilation | 交叉编译 | |
| artifact bundle | artifact bundle | 不译 |
| binary target | 二进制 target | |
| plugin / build tool plugin / command plugin | 插件 / 构建工具插件 / 命令插件 | |
| package registry | 包注册中心 | |
| package collection | 包集合 | |
| trait (package traits) | trait | 不译 |
| resolve / resolution | 解析 | |
| build configuration | 构建配置 | |
| build system | 构建系统 | |
| proposal | 提案 | |
| pitch | 推介 | |
| artifact（构建产物） | 产物 | artifact bundle 不译 |
| scratch directory | 暂存目录 | |
| toolset | 工具集 | |
| target triple | 目标三元组 | |
| umbrella header | 伞头文件 | |
| bridging header | 桥接头文件 | |
| checkout | 检出 | |
| source control | 源代码控制 | |
| package identity | 包标识 | |
| package release | 包发布版本 | |
| source archive | 源代码归档 | |
| scope（注册中心） | 作用域 | |
| credential store | 凭据存储 | |
| trust-on-first-use (TOFU) | 首次使用时信任（TOFU） | |
| signing identity | 签名身份 | |
| SBOM | 软件物料清单（SBOM） | |
| RFC 2119 关键词 | 必须（MUST）、不得（MUST NOT）、应当（SHOULD）、不应当（SHOULD NOT）、可以（MAY） | |

## 并发（迁移指南）

| 英文 | 中文 | 备注 |
| --- | --- | --- |
| concurrency | 并发 | |
| data race / data-race safety | 数据竞争 / 数据竞争安全 | |
| language mode | 语言模式 | |
| strict concurrency checking | 严格并发检查 | |
| isolation / isolation domain | 隔离 / 隔离域 | |
| actor / global actor | actor / 全局 actor | 不译 actor |
| main actor | 主 actor | `@MainActor` 保持原样 |
| Sendable / sendability | Sendable / 可发送性 | |
| task / task group | 任务 / 任务组 | |
| region-based isolation | 基于区域的隔离 | |
| upcoming feature | 即将推出的特性 | |
| incremental adoption | 渐进式采用 | |
| library evolution | 库演进 | |
| conformance | 遵循 | 与 TSPL 一致 |
| initializer | 构造器 | 与 TSPL 一致 |
| optional | 可选类型 | |
| closure | 闭包 | |
| continuation | 续体 | |
| critical section | 临界区 | |
| retroactive conformance | 追溯遵循 | |
| fix-it | 修复建议 | |

## DocC 特殊标题

`## Topics`、`## See Also` 是 DocC 的保留标题，保持英文；`## Overview` 译作「概述」，命令页的 `## Usage` 译作「用法」。
