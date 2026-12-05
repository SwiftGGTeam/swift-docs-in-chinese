# 将嵌入式 Swift 移植到新平台

实现嵌入式 Swift 要求任何平台（无论是托管环境还是裸机）提供的一小组运行时入口点。

## 概述

*平台*可以小到单文件裸机程序中几个手写的函数，也可以大到完整的 SDK 或 RTOS。所有平台的共同点是：它们都提供底层函数，每当程序使用了需要外界协助的特性（例如分配内存、调用 `print()` 或创建 `Mutex`）时，嵌入式 Swift 编译器和标准库就会调用这些函数。

如果你的目标平台已经提供了这些函数——无论是因为它公开了现有的 C SDK，还是因为你的工具链已经附带了相应的适配层（shim）（见下文“复用内置适配层”）——请改为参阅 <doc:IntegratingWithPlatforms> 和 <doc:Baremetal>：它们在本文所述这一层的基础上，介绍如何将 Swift 代码与*现有* SDK 连接，或者如何为*特定*开发板编写启动代码和寄存器访问代码。

较新的 Swift 工具链将这份约定正式定义为嵌入式 Swift 平台抽象层，声明于 [EmbeddedPlatform.h](https://github.com/swiftlang/swift/blob/main/stdlib/public/EmbeddedPlatform/swift/EmbeddedPlatform.h) 中。该头文件中声明的每个函数都与一个常见 POSIX 函数的签名相对应，因此在类 POSIX 平台上，其中许多函数只需一行代码转发即可。这些函数都不是无条件必需的。链接器只会拉入程序实际用到的那些函数，因此从不在堆上分配内存的程序不需要 `_swift_allocate`，从不创建互斥锁的程序也不需要互斥锁相关的函数。

## 复用内置适配层

由于每个入口点都只是一个具有指定签名的函数，你很少需要从零开始把它们全部写一遍。Swift 仓库在 [`stdlib/public/EmbeddedPlatform`](https://github.com/swiftlang/swift/tree/main/stdlib/public/EmbeddedPlatform) 下提供了几个现成的适配层，你可以直接链接它们（如果你的工具链为你的目标平台提供了预构建库），也可以将其复制过来作为起点：

- [EmbeddedPlatformPOSIX.swift](https://github.com/swiftlang/swift/tree/main/stdlib/public/EmbeddedPlatform/EmbeddedPlatformPOSIX.swift)（`swiftEmbeddedPlatformPOSIX`）基于 `posix_memalign`、`arc4random_buf`、`putchar` 和 `exit` 实现内存分配、随机数、控制台输出和退出。它们非常适合任何带有类 POSIX libc 的平台。
- [EmbeddedPlatformSingleThreaded.swift](https://github.com/swiftlang/swift/tree/main/stdlib/public/EmbeddedPlatform/EmbeddedPlatformSingleThreaded.swift)（`swiftEmbeddedPlatformSingleThreaded`）用简单的加锁计数检查和一个固定大小的数组来实现互斥锁和线程局部存储函数，并没有真正的加锁——只要你的程序从不在多个核心上运行，并且从不会在临界区中途被抢占，这就是正确的。
- [EmbeddedPlatformMultiThreadedPOSIX.c](https://github.com/swiftlang/swift/tree/main/stdlib/public/EmbeddedPlatform/EmbeddedPlatformMultiThreadedPOSIX.c)（`swiftEmbeddedPlatformMultiThreadedPOSIX`）基于 `pthread_mutex_t` 和 `pthread_key_t` 实现互斥锁和线程局部存储函数，适用于具有真正 pthreads 实现的平台。
- [EmbeddedPlatformMultiThreadedDarwin.c](https://github.com/swiftlang/swift/tree/main/stdlib/public/EmbeddedPlatform/EmbeddedPlatformMultiThreadedDarwin.c)（`swiftEmbeddedPlatformMultiThreadedDarwin`）基于 `os_unfair_lock` 实现互斥锁函数（递归情况下回退到 `pthread_mutex_t`），适用于 Darwin 目标平台。

这些部分彼此独立，因此你可以自由组合。例如，如果你的平台有类 POSIX 的 libc，但没有真正的并发，就可以把用于内存分配和打印的 POSIX 适配层，与用于互斥锁和线程局部存储的单线程适配层一起链接。如果你的工具链为你的目标平台提供了这些库的预构建版本，只需将它们添加到链接命令中即可（例如 `-lswiftEmbeddedPlatformPOSIX -lswiftEmbeddedPlatformSingleThreaded`）；确切的名称和可用性，请查看工具链的库搜索路径。

只有当你的平台不适合其中任何一个适配层时——因为它缺少类 POSIX 的 libc，或者需要一种这些适配层都未涵盖的线程模型——你才需要按照本文其余部分的说明自行实现这些入口点。

## 用 C 或 Swift 实现入口点

你可以用 C 实现其中任何一个函数。定义一个与 `EmbeddedPlatform.h` 中声明相匹配的函数，并将其链接到固件中，就像提供链接器所需的任何其他 C 符号一样。

你也可以直接用 Swift 实现它们，使用 `@implementation @c` 特性，让 C 头文件始终是签名的唯一可信来源，而不必手动声明一个与之对应的 `@_extern(c:)` 副本：

```swift
// -import-bridging-header path/to/EmbeddedPlatform.h
// -enable-experimental-feature Extern -enable-experimental-feature AllowRuntimeSymbolDeclarations

@export(interface)
@implementation @c
public func _swift_exit(_ code: Int) {
  while true {}
}
```

`@export(interface)` 会给函数一个唯一的、对外可见的定义，正是这一点让单独编译的标准库能够按符号名与之链接。

## 提供内存分配

`_swift_allocate(alignment:size:flags:)` 和 `_swift_deallocate(pointer:alignment:size:flags:)` 支撑着嵌入式 Swift 隐式执行的每一次堆分配：类实例、`Array`/`Dictionary`/`Set`/`String` 的写时复制缓冲区，以及像 `UnsafeMutablePointer.allocate` 这样的显式调用。`SWIFT_ALLOC_ZERO_MEMORY` 标志表示请求清零的内存，类似于 `calloc`。只有在启用 `TypedAllocation` 特性时才需要 `_swift_typedAllocate`；否则它可以直接转发给 `_swift_allocate`。

```c
void *_swift_allocate(size_t alignment, size_t size, swift_alloc_flags_t flags) {
  void *ptr = NULL;
  if (posix_memalign(&ptr, alignment, size) != 0) return NULL;
  if (flags & SWIFT_ALLOC_ZERO_MEMORY) memset(ptr, 0, size);
  return ptr;
}

void _swift_deallocate(void *ptr, size_t alignment, size_t size, swift_dealloc_flags_t flags) {
  free(ptr);
}
```

## 提供控制台输出

只有在使用 `print()` 或 `debugPrint()` 时才需要 `_swift_writeToStandardOutput(chars:count:)`。它接收一个 UTF-8 码点缓冲区（不以空字符结尾），并应返回写入的字节数。

```c
size_t _swift_writeToStandardOutput(const unsigned char *chars, size_t count) {
  for (size_t i = 0; i < count; i++) putchar(chars[i]);
  return count;
}
```

## 提供随机数

只有当程序使用 `SystemRandomNumberGenerator`（`shuffle()` 等方法背后的默认随机源）时，才需要 `_swift_generateRandom(buffer:nbytes:)`。建议使用密码学安全的随机源，但这不是必需的；通常可以把它转发给硬件 RNG，或在可用时转发给 `arc4random_buf`。

`_swift_generateRandomHashSeed(buffer:nbytes:)` 是一个单独的入口点，用于为 `Set` 和 `Dictionary` 使用的哈希提供种子。它不需要是密码学安全的，如果你想要确定性的哈希，甚至可以返回一个固定值。

## 提供互斥锁

只有在使用 `Synchronization.Mutex` 时，才需要 `_swift_mutex_init`、`_swift_mutex_destroy`、`_swift_mutex_lock`、`_swift_mutex_unlock` 和 `_swift_mutex_tryLock`。调用方会为你分配存储空间——至少 `EMBEDDED_SWIFT_MUTEX_NUM_WORDS` 个指针大小的字（默认为 8；如果你的互斥锁表示需要更多空间，可以用 `-Xcc -DEMBEDDED_SWIFT_MUTEX_NUM_WORDS=<n>` 覆盖）——并将其连同一个 `.checked` 标志一起交给 `_swift_mutex_init`，该标志用于选择启用误用诊断。

另一组单独的函数 `_swift_mutexRecursive_init`、`_swift_mutexRecursive_destroy`、`_swift_mutexRecursive_lock` 和 `_swift_mutexRecursive_unlock` 支撑可重入加锁，即同一执行上下文可以多次获取而不会死锁的互斥锁。它的存储空间大小单独由 `EMBEDDED_SWIFT_MUTEX_RECURSIVE_NUM_WORDS` 决定。`Synchronization.Mutex` 只需要非递归的那一组；递归函数目前由 Concurrency 库在内部使用，因此除非你也要提供 Concurrency 支持，否则可以跳过它们。

如果你的程序是单线程的，并且从不会被抢占，那么根本不需要真正的锁：只需记录互斥锁当前是否被持有，并在误用时触发陷阱即可，这正是标准库的单线程适配层所做的。如果你确实有真正的并发，就基于平台提供的机制来实现这些函数——硬件自旋锁、RTOS 互斥锁，或者在类 POSIX 目标平台上使用 `pthread_mutex_t`。

## 提供线程局部存储

`_swift_tls_init`、`_swift_tls_get` 和 `_swift_tls_set` 为运行时提供一小组固定的线程局部存储槽——共 `SWIFT_TLS_KEY_COUNT` 个——在内部用于独占性检查（当编译器以 `-enforce-exclusivity=checked` 构建时）、Concurrency 的任务局部值以及其他运行时簿记工作。键值紧密分布在 `[0, SWIFT_TLS_KEY_COUNT)` 范围内，因此可以直接把它们用作数组索引。`_swift_thread_isMain` 报告调用它的执行上下文是否是平台指定的主线程。

在单线程平台上，这些键的存储可以只是一个固定大小的指针数组，因为始终只有一个执行上下文。在多线程平台上，要用真正的线程局部存储来支撑它们，例如在类 POSIX 目标平台上使用 `pthread_key_t` 配合 `pthread_getspecific`/`pthread_setspecific`。

## 提供退出

`_swift_exit(code:)` 终止程序，并且不得返回。在托管平台上，这就是直接调用 `exit()`；在裸机上，它通常是一个无限循环或一次复位。

## 检查平台层版本

标准库本身公开了 `swift_getPlatformLayerVersion(major:minor:)`，它报告标准库构建时所预期的 `EMBEDDED_SWIFT_PLATFORM_VERSION_MAJOR`/`MINOR`。在你自己的启动代码中调用它，以确认链接的标准库与你构建适配层时所用的头文件版本一致。主版本号不匹配意味着这些入口点的 ABI 已发生变化，你的适配层需要更新：

```swift
var major = 0
var minor = 0
swift_getPlatformLayerVersion(&major, &minor)
precondition(major == EMBEDDED_SWIFT_PLATFORM_VERSION_MAJOR)
```
