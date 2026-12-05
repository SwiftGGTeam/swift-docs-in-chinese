# 管理外部依赖

了解嵌入式 Swift 编译会带来哪些外部系统依赖。

## 概述

嵌入式 Swift 会尽量减少外部依赖（即需要在链接时可用的函数），但这些依赖仍然存在。依赖通常分为两类：(1) Swift 标准库或嵌入式 Swift 运行时需要调用的函数，以及 (2) 由 LLVM 和编译器管线隐式添加的函数或符号。

对于 (1)，外部依赖只会根据被编译程序的实际用法而引入：

- 实例化类，或使用 UnsafeMutablePointer.allocate()
  - 依赖：`int posix_memalign(void **, size_t, size_t);`
  - 依赖：`void free(void *);`
- 使用 print()
  - 依赖：`int putchar(int);`
- 使用 Hashable、Set、Dictionary 或生成随机数的 API
  - 依赖：`void arc4random_buf(void *, size_t);`
- **动态独占性检查**（通过 `-enforce-exclusivity=checked` 启用）
  - 对于单线程环境，链接 `swiftExclusivitySingleThreaded` 库
  - 对于支持 C++11 线程局部存储的多线程环境，链接 `swiftExclusivityC11ThreadLocal`
  - 对于以上两者都不能满足的环境
    - 依赖：`void * _swift_getExclusivityTLS()`
    - 依赖：void `_swift_setExclusivityTLS(void *newValue)`
- 使用 `Synchronization.Mutex`，以下方式任选其一：
  - 实现[平台抽象头文件](https://github.com/swiftlang/swift/blob/main/stdlib/public/EmbeddedPlatform/swift/EmbeddedPlatform.h)中记录的 `_swift_mutex_*` 函数，或者
  - 对于单线程环境，链接 swiftEmbeddedPlatformSingleThreaded
  - 对于多线程环境，链接 swiftEmbeddedPlatformMultiThreadedPOSIX（POSIX libc）或 swiftEmbeddedPlatformMultiThreadedDarwin（用于 Apple 平台）

对于 (2)，外部依赖同样是由需要它们的特定代码触发的，但这些是更底层的模式，可能不太容易看出这些模式会导致外部依赖：

- **基本的内存复制和清零函数**
  - 出于各种原因而被使用（例如，在栈上使用结构体）
  - 依赖：`void *memset(void *, int, size_t);`
  - 依赖：`void *memcpy(void *, const void *, size_t);`
- **栈保护**（又称栈 cookie 或栈金丝雀）
  - 依赖：`void *__stack_chk_guard;`
  - 依赖：`void __stack_chk_fail(void);`
  - 可以使用 swiftc 的 `-disable-stack-protector` 标志禁用栈保护
- **原子操作内建函数**
  - 在 ISA 中没有直接支持 load-acquire/store-release 的 CPU 架构上，LLVM 会调用辅助函数来执行原子操作
  - 嵌入式 Swift 运行时中的引用计数需要它们（因此任何类的使用都会触发此依赖）
  - 使用 Synchronization 模块中的原子类型时也需要它们
- **乘法/除法/取模内建函数**
  - 在 ISA 中没有直接支持这些数学运算的 CPU 架构上
  - 依赖（Mach-O 上）：`__divti3`
  - 依赖（Mach-O 上）：`__modti3`
  - 依赖（使用 EABI 时）：`__aeabi_ldivmod`

这些 API 应当由用户和/或平台（通过 libc 或编译器内建库等基础库）提供。
