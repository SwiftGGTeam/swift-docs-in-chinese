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

## API 设计指南

| 英文 | 中文 | 说明 |
| --- | --- | --- |
| argument / argument label | 实参 / 实参标签 | |
| parameter | 参数 | |
| free function | 自由函数 | |
| base name | 基本名称 | |
| mutating / nonmutating | 可变 / 非可变 | |
| overload set | 重载集合 | |
| term of art | 专业术语 | |

## DocC

| 英文 | 中文 | 说明 |
| --- | --- | --- |
| documentation catalog | 文档目录 | |
| table of contents (page) | 目录页面 | |
| directive | 指令 | |
| symbol / symbol link | 符号 / 符号链接 | |
| abstract | 摘要 | |
| landing page | 着陆页 | |
| article | 文章 | |
| documentation extension file | 文档扩展文件 | |
| topic group | 主题组 | |
| aside | 旁注 | |
| code listing | 代码清单 | |
| snippet | 代码片段 | |
| tutorial / section / step | 教程 / 小节 / 步骤 | |
| chapter / volume | 章节 / 卷 | |
| assessment | 评估 | |
| documentation archive | 文档归档 | |
| hosting base path | 托管基础路径 | |

## 编译器与语言

| 英文 | 中文 | 说明 |
| --- | --- | --- |
| attribute | 特性 | 与 TSPL 一致 |
| existential type | 存在类型 | |
| metatype | 元类型 | |
| opaque type | 不透明类型 | |
| primary associated type | 主关联类型 | |
| witness table | 见证表 | |
| mangling | 修饰（mangling） | |
| specialization / monomorphization | 特化 / 单态化 | |
| type erasure | 类型擦除 | |
| diagnostic group | 诊断组 | |
| isolated conformance | 隔离遵循 | |
| complete concurrency checking | 完整并发检查 | |
| backtrace / backtracer | 回溯 / 回溯器 | |
| symbolication | 符号化 | |
| stack frame / frame pointer | 栈帧 / 帧指针 | |

## Testing

| 英文 | 中文 | 说明 |
| --- | --- | --- |
| test suite / test function / test case | 测试套件 / 测试函数 / 测试用例 | |
| parameterized test | 参数化测试 | |
| expectation | 预期 | |
| issue / known issue | 问题 / 已知问题 | |
| exit test | 退出测试 | |
| attachment / tag | 附件 / 标签 | |
| trait | trait | 不译 |

## 平台与工具

| 英文 | 中文 | 说明 |
| --- | --- | --- |
| Embedded Swift | 嵌入式 Swift | |
| baremetal | 裸机 | |
| microcontroller / board | 微控制器 / 开发板 | |
| firmware / flash | 固件 / 烧录 | |
| peripheral / register / pin | 外设 / 寄存器 / 引脚 | |
| linker script / vector table | 链接器脚本 / 向量表 | |
| host / guest（Wasm） | 宿主 / 客体 | |
| container image | 容器镜像 | |
| snapshot / nightly snapshot | 快照 / 每日快照 | |
| subcommand / flag | 子命令 / 标志 | |
| workspace / command palette | 工作区 / 命令面板 | |
| launch configuration | 启动配置 | |
| code coverage | 代码覆盖率 | |
| wrapper / binding（swift-java） | 包装 / 绑定 | |
| Java constructor | 构造函数 | 与 Swift 的「构造器」区分 |
| classpath / thunk / arena | 不译 | |
| observability / telemetry / trace / metrics | 可观测性 / 遥测 / 追踪 / 指标 | |

## DocC 特殊标题

`## Topics`、`## See Also` 是 DocC 的保留标题，保持英文；`## Overview` 译作「概述」，命令页的 `## Usage` 译作「用法」。
