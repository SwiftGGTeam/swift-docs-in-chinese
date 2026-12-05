# 使用回溯调试服务

在 Linux 上解读 Swift 服务的崩溃跟踪信息，找到出错的代码。

## 概述

当你的 Swift 服务在 Linux 上崩溃时，运行时会启动一个辅助进程 `swift-backtrace`，它会打印一份栈跟踪，描述当时正在运行什么以及在哪里失败。本文介绍如何从容器中持久保存跟踪信息、阅读其结构、将栈帧映射回源代码、识别常见的崩溃模式，以及在本地重现崩溃。

关于跟踪信息所响应的配置选项，请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。要在容器镜像中安装回溯器，请参阅 <doc:packaging#在运行时镜像中包含回溯器>。

### 从容器中持久保存回溯信息

容器退出后，它的文件系统也随之消失，因此如果崩溃时把跟踪信息写入容器内的文件，这份跟踪信息就会丢失。为了得到持久且可访问的崩溃文件，请把跟踪信息写入运行容器时挂载的卷。例如，如果你在 `/var/crash-logs` 挂载了一个卷，就使用以下配置：

```Dockerfile
ENV SWIFT_BACKTRACE=enable=yes,interactive=no,symbolicate=off,output-to=/var/crash-logs/
```

使用 `docker run` 或 Apple container 时，使用 `-v` 选项挂载卷；使用 Kubernetes 时，在该路径挂载一个 `PersistentVolume` 或基于 `emptyDir` 的卷。

当 `output-to` 解析为一个目录时，回溯器会把每次崩溃写入该目录中一个名称唯一的文件，因此一连串的崩溃不会覆盖先前的跟踪信息。`symbolicate=off` 设置可以让生产环境中的崩溃处理保持快速；关于之后如何解析符号，请参阅 <doc:debugging-a-service-using-a-backtrace#将栈帧映射到源代码>。

关于捕获文件的格式（文本或 JSON）以及其他输出选项，请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。

### 阅读跟踪信息的结构

一份捕获到的跟踪信息由四部分组成：指明信号的头部、回溯器捕获的每个线程对应的线程块、每个线程内部的栈帧列表，以及一个可选的镜像列表。下面是一份有代表性的跟踪信息（有删节）：

```
*** Program crashed: Bad pointer dereference at 0x0000000000000010 ***

Platform: Linux x86_64

Thread 0 "myservice" crashed:

0 0x000055a9c4001234 MyService.handleRequest(_:) + 132 in myservice at Handler.swift:84
1 0x000055a9c4002345 closure #1 in MyService.run() + 66 in myservice at Service.swift:42
2 0x000055a9c4003456 MyService.run() + 280 in myservice at Service.swift:28
3 0x00007f1234567890 swift_runJob + 48 in libswift_Concurrency.so
```

头部这一行指明了**信号**和**故障地址**。在 Linux 上，常见的信号有：`SIGSEGV`（错误的内存访问）、`SIGILL` 和 `SIGTRAP`（Swift 运行时陷阱——见下表）、`SIGABRT`（主动中止，由 `abort()` 和强制类型转换（`as!`）失败引发）、`SIGBUS`（未对齐访问或访问超出内存映射文件末尾）以及 `SIGFPE`（算术异常，包括整数除以零）。

Swift 运行时陷阱（强制解包 `nil`、索引越界、对会抛出错误的调用使用 `try!`、算术溢出、`precondition`、`fatalError`）会被降级为一条 CPU 陷阱指令。在 x86_64 上（陷阱降级为 `ud2`），内核将其报告为 `SIGILL`；在 aarch64 上（陷阱降级为 `brk #1`），内核将其报告为 `SIGTRAP`。

**线程行**指明了哪个线程发生了崩溃。默认情况下，回溯器只捕获崩溃的线程。使用 `SWIFT_BACKTRACE=threads=all` 可以查看所有线程，这在诊断死锁时很有帮助。更多信息请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。

每个**栈帧行**的形式如下：

```
<index> <address> <symbol> + <offset> in <image> at <path>:<line>
```

> Note: 在纯文本格式中，如果生成崩溃报告时能够访问源代码，Swift 回溯还可能会在输出中包含源代码。

回溯器默认会对符号进行反修饰（demangle）。只有当二进制文件带有 DWARF 调试信息，并且你使用 `symbolicate=full`（默认值）运行时，才会出现 `at <path>:<line>` 部分。经过剥离的生产环境二进制文件产生的栈帧可能只有地址和镜像名称。Swift 回溯会尝试找到最近的可见符号。

默认情况下，跟踪信息包含崩溃线程的寄存器和已加载镜像列表。你可以调整或禁止输出这两部分内容；请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。

### 将栈帧映射到源代码

符号化——把地址转换为函数名、文件和行号——是有实际开销的。默认设置 `symbolicate=full` 会为每个捕获的栈帧遍历 DWARF 信息，对于大型二进制文件，这会明显延长崩溃处理的时间。生产环境的服务通常在崩溃时捕获轻量的跟踪信息，再离线解析符号。

**崩溃时，在生产环境中。**

构建剥离了调试信息的生产环境二进制文件，并使用 `SWIFT_BACKTRACE=symbolicate=off` 运行。每个捕获的栈帧都带有它的地址及其所属的镜像（二进制文件或共享库）——这足以在之后解析到源代码。关于 `symbolicate` 的全部取值以及 `off`、`fast` 和 `full` 之间的取舍，请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。

**事后分析，在开发机或构建机上。**

保留与跟踪信息来自同一次构建的未剥离二进制文件，或者单独的 DWARF 调试信息包。有了这个产物之后：

```bash
# Resolve an address to a file:line and (mangled) symbol name.
llvm-symbolizer --obj=path/to/unstripped/myservice 0x000055a9c4001234

# Demangle the resulting Swift symbol names if needed.
swift demangle "$1MyService13handleRequestyAA8ResponseVAA7RequestVF"
```

**使用单独的调试信息文件。**

把调试信息作为附属文件发布，而不是嵌入到二进制文件中（请参阅 <doc:building#将调试信息拆分到附属文件中>）。把附属文件放在符号化工具会查找的位置：首先是 `objcopy --add-gnu-debuglink` 记录的路径（先相对于二进制文件解析，然后在 `/usr/lib/debug/<binary-dir>/` 下查找），然后是位于 `/usr/lib/debug/.build-id/<first-2-hex>/<remaining-hex>.debug` 的构建 ID 索引，其中的十六进制数字来自二进制文件的构建 ID。安装 `-debuginfo` 和 `-dbgsym` 包时，它们会填充构建 ID 索引，因此在安装了匹配的调试信息包的开发机上，符号解析是透明进行的：

```
/usr/bin/MyServer                                # stripped, build ID ab12cd34...
/usr/lib/debug/.build-id/ab/12cd34....debug      # sidecar
```

附属文件就位后，同样的 `llvm-symbolizer` 调用就能解析出文件和行号：

```bash
llvm-symbolizer --obj=/usr/bin/MyServer 0x000055a9c4001234
```

`llvm-symbolizer` 会从剥离后的二进制文件中读取构建 ID，在索引路径上找到匹配的附属文件，并从其 DWARF 信息中提取源代码位置。如果构建 ID 不匹配，符号化工具会退而只输出地址；请对两个文件分别运行 `readelf -n` 来确认它们是否配对（请参阅 <doc:building#验证构建-ID-是否匹配>）。

在这个阶段，时间并不关键，因此在完整的反修饰和内联栈帧解析上花费 CPU 是可以接受的。Linux binutils 中的 `addr2line` 等工具同样可用；选择你的构建环境中已有的工具即可。

### 识别崩溃模式

信号以及运行时在跟踪信息之前打印的消息，通常就足以判断出错误的类型。

| 信号和消息 | 典型原因 |
|---|---|
| **陷阱** + `Fatal error: Index out of range` | 集合访问越界 |
| **陷阱** + `Fatal error: Unexpectedly found nil while unwrapping an Optional value` | 强制解包（`!`）值为 `nil` 的可选类型 |
| **陷阱** + `Fatal error: 'try!' expression unexpectedly raised an error` | 对抛出了错误的调用使用了 `try!` |
| **陷阱** + `Fatal error: Arithmetic operation ... overflow` | 会触发陷阱的整数运算 |
| **陷阱** + `Precondition failed: <message>` 或 `Fatal error: <message>` | 调用了 `precondition()` 或 `fatalError()` |
| `SIGABRT` + `Could not cast value of type ...` | 强制类型转换（`as!`）失败 |
| `SIGABRT` | 在 Swift 或 C 依赖中直接调用了 `abort()` |
| `SIGSEGV`，栈帧位于你的不安全指针或 C 互操作代码中 | 该代码中存在内存安全违规 |
| `SIGSEGV`，栈帧只位于 libc 或运行时中 | 很可能是之前的代码造成了堆损坏 |
| `SIGSEGV`，栈帧呈现很深且高度一致的递归模式 | 栈溢出 |

对于运行时陷阱导致的崩溃（上表中的**陷阱**行），需要修复的地方几乎总是在跟踪信息中属于*你自己*代码的最顶层栈帧——标准库的陷阱就在它上面几帧的位置。对于不安全代码或依赖中的 `SIGSEGV`，最顶层的栈帧指明了是哪个调用触及了错误的内存，但真正的原因往往在更早的代码中：它产生了错误的指针，或者释放了仍在使用的内存。

### 在本地重现

一旦确定了可疑的调用位置，就捕获触发它的输入——请求体、环境变量、挂载的文件以及已配置的客户端状态——然后在本地重新运行服务。有两种有用的方式：

- **在 `lldb` 下运行**。使用 `lldb` 启动服务，让它在崩溃时停下来，以便实时检查变量和线程。
- **使用交互式回溯器重新运行**。设置 `SWIFT_BACKTRACE=interactive=yes`，这样回溯器会在崩溃时进入一个类似调试器的提示符，而不是打印信息后退出。关于该选项，请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。交互模式需要 TTY，因此它是在开发机上使用的工具，而不是生产环境的设置。

### 诊断缺失的回溯信息

如果崩溃完全没有产生跟踪信息，或者产生的跟踪信息只有几帧就结束了，原因几乎总是以下几种之一：

- term 运行时镜像中没有辅助程序二进制文件：精简（slim）和 distroless 基础镜像不包含 `swift-backtrace`。请把 `swift-backtrace-static` 复制到镜像中——请参阅 <doc:packaging#在运行时镜像中包含回溯器>。

- term 运行时找不到辅助程序：运行时会在相对于 Swift 根目录的一组固定位置中查找；它不会参考 `PATH`。对于不遵循工具链目录布局的静态链接二进制文件，请设置 `SWIFT_BACKTRACE=swift-backtrace=<absolute-path>` 或 `SWIFT_ROOT=<root>`。关于查找顺序，请参阅 [Swift 回溯参考](https://github.com/swiftlang/swift/blob/main/docs/Backtracing.rst#how-do-i-configure-backtracing)。

- term 未挂载 `/proc`：回溯器通过 `/proc/<pid>/` 枚举线程并定位已加载的镜像。使用精简文件系统运行的容器并不总是挂载了它；请重新启用 `/proc`。

- term 缺少帧指针：快速栈展开器依靠帧指针工作，因此使用 `-fomit-frame-pointer` 构建的二进制文件（或以这种方式构建的 C/C++ 依赖）产生的跟踪信息会在第一个没有帧指针的栈帧处停止。当前的 Swift 工具链在 Linux 服务器架构上的发布构建中会保留帧指针。请使用 `-fno-omit-frame-pointer` 重新构建受影响的依赖。
