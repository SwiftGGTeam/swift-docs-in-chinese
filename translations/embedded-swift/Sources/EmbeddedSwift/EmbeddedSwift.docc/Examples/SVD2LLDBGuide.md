# 使用 SVD2LLDB 进行调试

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-pico-lldb", purpose: download, label: "Open on GitHub")
}

利用 LLDB 的硬件调试功能，在 Raspberry Pi Pico 开发板上调试嵌入式 Swift 代码。

## 概述

在本指南中，我们将为一块 **Raspberry Pi RP2040 / RP2350 开发板**构建一个示例 I2C 嵌入式应用，其中包含几个 bug。然后，我们将使用 LLDB 找出并修复这些 bug。

要调试开发板，你需要将硬件调试器与在计算机上运行的软件配合使用。硬件调试器连接到开发板的调试引脚，在微控制器运行时为你的计算机提供底层访问能力。LLDB 连接到你的开发板，让你可以暂停程序、检查其状态，并逐步执行代码以查找问题。为此，你需要一个能与硬件调试器通信、并提供 LLDB 可用的调试接口的软件，例如 OpenOCD。

## 前提条件
- 安装**支持嵌入式的 Swift**、**LLDB** 和 **SVD2LLDB**（说明见下文）
- 一块基于 Raspberry Pi **RP2350 / RP2040** 的开发板，可以访问其 SWD（调试）引脚，并带有一个 LED。只要板载 LED 直接连接到 GPIO，就可以使用板载 LED；否则，你可以使用外部 LED。
- 一个 **SWD / JTAG 硬件调试器**，能够借助 *OpenOCD* 等软件建立 GDB 远程调试协议连接。

> Note: 如果你有另一块 RP2350 / RP2040 开发板或一个 Raspberry Pi Debug Probe，可以通过 OpenOCD 用它来进行调试。


### 安装 Swift、LLDB 和 SVD2LLDB

要安装用于嵌入式开发的 Swift，请按照 <doc:InstallEmbeddedSwift> 中的说明操作，它会指导你使用 swiftly 安装支持嵌入式 Swift 的最新开发快照。该工具链包含 LLDB 调试器，因此你无需单独安装它。

SVD2LLDB 是一个 LLDB 插件，它通过提供对硬件寄存器的语义化访问来增强固件调试能力。要安装 SVD2LLDB，请按照 [swift-mmio 文档中](https://swiftpackageindex.com/apple/swift-mmio/documentation/svd2lldb/buildingsvd2lldb)的说明操作。

如果你刚开始接触 LLDB，除了本指南之外，我们还建议你看看[相关的 WWDC 讲座](https://developer.apple.com/videos/play/wwdc2022/110370)以及 [LLDB 文档](https://lldb.llvm.org)。

## 构建嵌入式应用
从 [swift-embedded-examples 仓库](https://github.com/swiftlang/swift-embedded-examples/tree/main/rpi-pico-lldb/)下载入门应用项目。`start-tutorial` 文件夹包含本教程的起点，`finished-tutorial` 文件夹则包含一个已完成、已修复的项目示例。

打开 `start-tutorial` 后，构建你的应用：
```shell
$ cd rpi-pico-lldb/start-tutorial; make BOARD=RP2040 // or BOARD=RP2350
```

构建文件，包括 `Application` Mach-O 二进制文件和 `Application.uf2`，都会被写入 `.build` 目录：

```shell
$ ls -lh .build/armv7em-apple-none-macho/debug | grep Application 
-rwxr-xr-x@  1 cmd  staff   342K Jan  9  9:41 Application
-rw-r--r--@  1 cmd  staff    40K Jan  9  9:41 Application.bin
drwxr-xr-x@ 13 cmd  staff   416B Jan  9  9:41 Application.build
-rw-r--r--@  1 cmd  staff   340K Jan  9  9:41 Application.disassembly
-rw-r--r--@  1 cmd  staff   1.7M Jan  9  9:41 Application.mangled.map
-rw-r--r--@  1 cmd  staff   2.1M Jan  9  9:41 Application.map
drwxr-xr-x@  3 cmd  staff    96B Jan  9  9:41 Application.product
-rw-r--r--@  1 cmd  staff    81K Jan  9  9:41 Application.uf2
```

在继续之前，不妨先看看这个项目的源代码。这是一个简单的示例：一个由 Pico 的 `i2c0` 接口表示的 I2C 设备，连接到一个假想的特殊 I2C 外设存储器，该存储器由 `i2c1` 接口模拟：

```swift
@main
struct Application {
  static func main() {
    enableInterfaces()
    let controller = I2CController(i2c0SclPin: i2c0SclPin, i2c0SdaPin: i2c0SdaPin)
    let memory = MemoryI2CDevice(i2c1SclPin: i2c1SclPin, i2c1SdaPin: i2c1SdaPin)

    // We first save a byte in our I2C memory.
    // Then, we read the saved byte, to check that everything works.

    // Configure I2C target (address of memory)
    controller.configBus(targetPeripheral: 0x43)

    // Controller sends byte to I2C memory
    let txByte: UInt8 = 0xA5
    controller.writeByte(txByte)

    // Memory I2C peripheral reads & saves byte, incremented
    memory.receiveBytesToMemory()

    // Controller requests byte from I2C Memory
    controller.requestByteFromMemory()

    // Memory serves the incremented byte
    memory.serveBytesFromMemory()

    // Controller receives the byte
    guard let readValue = controller.receiveRequestedBytesFromMemory() else {
      blinkFailForever(1)
    }

    // Validate the transmission
    if readValue != nil && readValue == txByte + 1 {
      ledSuccess()
    } else {
      blinkFailForever(2)
    }
  }
}
```

我们这个特殊的存储器会把保存到其中的每个值加一。

## 开发板初始设置
在本教程中，你需要将 `i2c0` 和 `i2c1` 接口的 `SDA` 和 `SCL` 引脚连接起来。建议使用外部上拉电阻。

下面提供了一个适用于 Raspberry Pi Pico / Pico 2 的 Fritzing 原理图示例：

![Raspberry Pi Pico 连接的 Fritzing 示意图](SVD2LLDBGuide-schematic.png)

如果你使用的是其他 RP2040 / RP2350 开发板，或者使用了不同的引脚，你可能需要[修改 Application.swift 源文件中的 I2C 引脚编号](https://github.com/swiftlang/swift-embedded-examples/blob/main/rpi-pico-lldb/start-tutorial/Sources/Application/Application.swift)。

完成上述连接后，将调试器连接到开发板的 SWD 引脚。更多信息请参阅你的硬件调试器的文档。

> Note: 如果你有另一块 Pico 或一个 Raspberry Pi Debug Probe，可以用它来进行调试。请查看 Raspberry Pi 的[文档](https://www.raspberrypi.com/documentation/microcontrollers/debug-probe.html)和 [picoprobe GitHub 仓库](https://github.com/raspberrypi/debugprobe)来设置调试器。

## 上传固件
现在是时候运行并调试这个应用程序了。

用 USB 线将 Raspberry Pi Pico 开发板连接到你的 Mac，并确保它处于 USB 大容量存储固件上传模式。具体做法是*在插入开发板的同时按住 BOOTSEL 按钮*。

随后 Pico 应当会以已挂载卷的形式出现在 /Volumes 中（通常名为 RPI-RP2 或 RP2350）：

```shell
$ ls -alh /Volumes
lrwxr-xr-x   1 root  wheel      1 Jan  9  9:41 Macintosh HD -> /
drwx------@  1 cmd   staff    16K Jan  9  2007 RP2350
```

将 UF2 文件复制到这个卷中，可以在访达中将 `Application.uf2` 拖到新挂载的设备上，也可以通过终端完成：

```shell
$ cp .build/armv7em-apple-none-macho/debug/Application.uf2 /Volumes/RP2350
```

复制 UF2 文件后，Pico 会自动安装固件、重新启动并运行该固件。你上传的固件保存在 RAM 而不是闪存中，因此如果拔下开发板，RAM 会被清空，你的程序也会丢失。在这种情况下，你需要重复这个过程来重新烧录。

## 连接 LLDB

要使用 LLDB，需要将它连接到你的开发板。这需要借助硬件 SWD 调试器和兼容的调试服务器程序（例如 OpenOCD）来完成。

### 使用 OpenOCD
如果你的硬件 SWD 调试器受支持，就可以使用 OpenOCD 作为 LLDB 与开发板之间的桥梁。

OpenOCD 是一个连接到硬件调试器的程序，它提供了一个接口，供 LLDB 用来连接和控制你的开发板。

> Note: OpenOCD 以前有一个 bug，可能会导致 LLDB 无法连接到你的开发板。这个问题已在提交 [22e1e1b](https://review.openocd.org/q/22e1e1b33e844c343eb3f24d24f630e2471d2b27) 中修复。请确保你使用的版本包含这个补丁。Raspberry Pi 分支中对应的提交是 [acff23f](https://github.com/raspberrypi/openocd/commit/acff23ffd100479d6481a1155123774b79a990b9)。

使用两个终端来设置调试。对于使用 Raspberry Pi 的 OpenOCD 移植版的基于 Pico 的调试探针，在其中一个终端中运行以下命令：

```shell
$ sudo src/openocd -s tcl -f interface/cmsis-dap.cfg -f target/rp2350.cfg -c "adapter speed 5000" -c 'gdb_memory_map disable'
Open On-Chip Debugger 0.12.0
Licensed under GNU GPL v2
For bug reports, read
	http://openocd.org/doc/doxygen/bugs.html
Info : Hardware thread awareness created
Info : Hardware thread awareness created
ocd_process_reset_inner
adapter speed: 5000 kHz

Info : Listening on port 6666 for tcl connections
Info : Listening on port 4444 for telnet connections
Info : Using CMSIS-DAPv2 interface with VID:PID=0x2e8a:0x000c, serial=E6614103E724342F
Info : CMSIS-DAP: SWD supported
Info : CMSIS-DAP: Atomic commands supported
Info : CMSIS-DAP: Test domain timer supported
Info : CMSIS-DAP: FW Version = 2.0.0
Info : CMSIS-DAP: Interface Initialised (SWD)
Info : SWCLK/TCK = 0 SWDIO/TMS = 0 TDI = 0 TDO = 0 nTRST = 0 nRESET = 0
Info : CMSIS-DAP: Interface ready
Info : clock speed 5000 kHz
Info : SWD DPIDR 0x4c013477
Info : [rp2350.cm0] Cortex-M33 r1p0 processor detected
Info : [rp2350.cm0] target has 8 breakpoints, 4 watchpoints
Info : [rp2350.cm1] Cortex-M33 r1p0 processor detected
Info : [rp2350.cm1] target has 8 breakpoints, 4 watchpoints
Info : starting gdb server for rp2350.cm0 on 3333
Info : Listening on port 3333 for gdb connections
```

现在你的机器上已经运行了一个调试服务器。请保持这个终端打开，并且在另一个终端中使用 `lldb` 期间不要关闭该程序。

### 将 LLDB 连接到调试服务器
使用你的 `Application` Mach-O 运行 lldb，并连接到调试服务器（这里连接的是 OpenOCD 服务器的端口 `3333`，如上一节所示）。

```shell
$ lldb .build/armv7em-apple-none-macho/debug/Application
(lldb) target create "/Users/cmd/swift-embedded-examples/rpi-pico-lldb/start-tutorial/.build/armv7em-apple-none-macho/debug/Application"
Current executable set to '/Users/cmd/swift-embedded-examples/rpi-pico-lldb/start-tutorial/.build/armv7em-apple-none-macho/debug/Application' (armv7em).
(lldb) gdb-remote 3333
Process 1 stopped
* thread #1, stop reason = signal SIGINT
    frame #0: 0x200053fe Application`interrupt at Support.c:92:3
   89  	}
   90  	
   91  	void interrupt(void) {
-> 92  	  while (1) {}
   93  	}
   94  	
frame #0: 0x200053fe Application`interrupt at Support.c:97:3
   94  	}
   95  	
   96  	void interrupt(void) {
-> 97  	  while (1) {}
   98  	}
   99  	
   100  	__attribute((section("__DATA,stack"), aligned(32)))
Target 0: (Application) stopped.
```

现在你已经连接上了！如果你看到的是汇编输出而不是 Swift / C 代码，请确保你向 LLDB 提供了正确的 Mach-O 路径。如果路径没有问题，那么值得注意的是，Raspberry Pi Pico 有 2 个核心，它们在 LLDB 中显示为 2 个线程，而我们当前的示例只在其中一个核心上运行。可以使用 `thread sel` 命令来选择开发板的核心：

```shell
(lldb) thread sel 2
* thread #2
    frame #0: 0x000000da
->  0xda: ldr    r0, [r4, #0x50]
    0xdc: lsrs   r0, r0, #0x1
    0xde: blo    0xd8
    0xe0: ldr    r0, [r4, #0x58]
(lldb) thread sel 1
* thread #1, stop reason = signal SIGINT
    frame #0: 0x200053fe Application`interrupt at Support.c:92:3
   89  	}
   90  	
   91  	void interrupt(void) {
-> 92  	  while (1) {}
   93  	}
   94  	
frame #0: 0x200053fe Application`interrupt at Support.c:97:3
   94  	}
   95  	
   96  	void interrupt(void) {
-> 97  	  while (1) {}
   98  	}
   99  	
   100  	__attribute((section("__DATA,stack"), aligned(32)))
(lldb)  
```

没有被我们的代码使用的那个核心，目前正在芯片自带的引导加载程序（ROM）代码中空转。LLDB 没有开发板 ROM 的符号，因此只能显示原始的汇编指令。

否则，如果你在两种情况下看到的都是汇编代码，那么你可能正在查看开发板的引导加载程序（也就是它的 ROM）代码。你可能还没有执行到 Swift 代码。一个简单的检查方法是查看当前指令的地址——在 RP2040/RP2350 上，Boot ROM 被内存映射到从 `0x00000000` 开始的位置，因此任何位于低端 `0x0000xxxx` 范围内的地址通常都在引导加载程序中。输入 `continue`，并检查你的开发板是否在等待上传固件（检查它是否没有作为已挂载卷出现在 `/Volumes` 中）。然后输入 `process-interrupt` 或按下 Control + C（`^C`）来中断程序。

## 使用 LLDB 查找 bug

现在是查找 bug 的时候了。如果你看一下这个示例应用程序，就会发现它本应进入板载 LED 闪烁的阶段；然而，你很可能看不到任何 LED 亮起。

### 发现第一个问题

使用 `thread backtrace` / `bt` 查看回溯，找出执行停在了哪里：

```shell
* thread #1, stop reason = signal SIGINT
    frame #0: 0x200053fe Application`interrupt at Support.c:97:3
   89  	}
   90  	
   91  	void interrupt(void) {
-> 92  	  while (1) {}
   94  	}
   95  	
   96  	void interrupt(void) {
-> 97  	  while (1) {}
   98  	}
   99  	
   100  	__attribute((section("__DATA,stack"), aligned(32)))
   94  	
   95  	__attribute((section("__DATA,stack"), aligned(32)))
(lldb) bt
* thread #1, stop reason = signal SIGINT
  * frame #0: 0x200053fe Application`interrupt at Support.c:97:3
    frame #1: 0x20000dba Application`Swift._assertionFailure(_: Swift.StaticString, _: Swift.StaticString, file: Swift.StaticString, line: Swift.UInt, flags: Swift.UInt32) -> Swift.Never at <compiler-generated>:0
    frame #2: 0x20003c9a Application`generic specialization <RP2350.PADS_BANK0.GPIO, Swift.UInt32> of MMIO.RegisterArray<τ_0_0 where τ_0_0: MMIO.RegisterValue>.subscript.getter : <τ_0_0 where τ_1_0: Swift.BinaryInteger>(τ_1_0) -> MMIO.Register<τ_0_0> at RegisterArray.swift:174:5
    frame #3: 0x20003b72 Application`Application.configureLedPinSIO(Swift.UInt32) -> () at OnboardLED.swift:28:18
    frame #4: 0x20000968 Application`Application.enableInterfaces() -> () at Application.swift:91:5
    frame #5: 0x20000bbc Application`static Application.Application.main() -> () at Application.swift:104:5
    frame #6: 0x20000d6c Application`static Application.Application.$main() -> () at <compiler-generated>:0
    frame #7: 0x20000d78 Application`Application_main at Application.swift:0
    frame #8: 0x200053ee Application`reset at Support.c:92:19
    frame #9: 0x000002f4
```

这看起来像是一个断言失败。代码现在处于一个无限的 `interrupt()` 循环中。第 `#1` 帧是我们的断言失败，第 `#2` 帧似乎与 Swift MMIO 有关。而从第 `#3` 帧开始，函数调用都与我们的 Application 代码本身有关。

> `interrupt()` 充当故障处理程序，因为向量表中的相关条目都指向它。向量表定义在 `Support.c` 中。

要查看代码在第 `#2` 帧中停在 Swift MMIO 内部的什么位置，请使用 `frame select <frame_number>`：
```shell
(lldb) frame sel 2
frame #2: 0x20003c9a Application`generic specialization <RP2350.PADS_BANK0.GPIO, Swift.UInt32> of MMIO.RegisterArray<τ_0_0 where τ_0_0: MMIO.RegisterValue>.subscript.getter : <τ_0_0 where τ_1_0: Swift.BinaryInteger>(τ_1_0) -> MMIO.Register<τ_0_0> at RegisterArray.swift:174:5
   171 	  ) -> Register<Value> where Index: BinaryInteger {
   172 	    #if hasFeature(Embedded)
   173 	    // FIXME: Embedded doesn't have static interpolated strings yet
-> 174 	    precondition(
   175 	      0 <= index && index < self.count,
   176 	      "Index out of bounds")
   177 	    #else
```

看起来代码存在越界问题。幸运的是，Swift MMIO 捕获了它，因此导致的是断言失败，而不是段错误。

通过查看与 Application 代码相关的帧，找出是什么触发了这个问题：

```shell
(lldb) frame sel 3
frame #3: 0x20003b72 Application`Application.configureLedPinSIO(Swift.UInt32) -> () at OnboardLED.swift:28:18
   25  	// GPIO config (LED via SIO)
   26  	func configureLedPinSIO(_ pin: UInt32) {
   27  	  // Pad electrical properties
-> 28  	  pads_bank0.gpio[pin].modify { rw in
   29  	    rw.raw.od = 0        // outputs enabled
   30  	    rw.raw.ie = 0        // input disabled
   31  	    rw.raw.pue = 0       // no pull-up
(lldb) frame sel 4
frame #4: 0x20000968 Application`Application.enableInterfaces() -> () at Application.swift:91:5
   88  	    while resets.reset_done.read().raw.i2c1 == 0 {}
   89  	
   90  	    // LED pin init
-> 91  	    configureLedPinSIO(ledPin)
   92  	    ledSet(false)
   93  	
   94  	    // I2C pins config
(lldb) frame sel 5
frame #5: 0x20000bbc Application`static Application.Application.main() -> () at Application.swift:104:5
   101 	@main
   102 	struct Application {
   103 	  static func main() {
-> 104 	    enableInterfaces()
   105 	    let controller = I2CController(i2c0SclPin: i2c0SclPin, i2c0SdaPin: i2c0SdaPin)
   106 	    let memory = MemoryI2CDevice(i2c1SclPin: i2c1SclPin, i2c1SdaPin: i2c1SdaPin)
   107 	
(lldb)
```

查看源代码，你可以在第 5 帧中看到，我们当时正在尝试启用开发板的相关接口，例如 I2C。第 3 帧和第 4 帧表明，错误的越界访问发生在配置 LED 引脚的时候。具体来说，`pads_bank0.gpio[pin]` 失败了，很可能是因为引脚编号不正确。

在代码库中搜索 `ledPin`，你会发现它被初始化为 `100`：

```swift
// Board LED
let ledPin: UInt32 = 100
```

Raspberry Pi Pico 只有 40 个物理引脚，其中包括 26 个 GPIO；用 `100` 作为 LED 引脚编号是一个奇怪且错误的选择。你需要将其改为你的开发板上板载 LED 的正确 GPIO 编号；如果你更想使用外部 LED（或者开发板没有直接连接到 GPIO 的简单板载 LED），也可以改为你自选的外部 GPIO 编号。

完成修改后，重新构建固件。

### 在应用的入口点上设置断点
构建好固件之后，就该重新烧录了。

这一次，尝试在 `static Application.Application.main()` 上设置一个断点。在某些场景下这很有帮助，比如当你不想直接开始运行代码，而是希望停在某些指令处时。

按住 `BOOTSEL` 的同时将开发板重新连接到计算机，并挂接 OpenOCD 调试器。在将 `Application.uf2` 上传到已挂载的卷之前，用新的二进制文件重新启动 lldb，并设置一个断点：

```shell
$ lldb .build/armv7em-apple-none-macho/debug/Application
(lldb) target create "/Users/cmd/swift-embedded-examples/rpi-pico-lldb/start-tutorial/.build/armv7em-apple-none-macho/debug/Application"
Current executable set to '/Users/cmd/swift-embedded-examples/rpi-pico-lldb/start-tutorial/.build/armv7em-apple-none-macho/debug/Application' (armv7em)
(lldb) breakpoint set --hardware -n main 
Breakpoint 1: 2 locations.
(lldb) br list
Current breakpoints:
1: name = 'main', locations = 2, resolved = 2, hit count = 0
  1.1: where = Application`static Application.main() + 24 at Application.swift:104:5, address = 0x20000bb8, resolved, hardware, hit count = 0 
  1.2: where = Application`Application_main at Application.swift, address = 0x20000d70, resolved, hardware, hit count = 0 

(lldb)
```

之后，将 LLDB 挂接到 OpenOCD 的调试端口：
```shell
(lldb) gdb-remote 3333
Process 1 stopped
* thread #1, stop reason = signal SIGINT
    frame #0: 0x00000000
->  0x0: movs   r0, r0
    0x2: and    r0, r0, #0x89
    0x6: movs   r0, r0
    0x8: lsls   r1, r7, #0xb
Target 0: (Application) stopped.
(lldb) continue
```

注意，应用程序停在了开发板的引导加载程序代码中（根据当前指令的地址判断）。输入 `continue` 让引导加载程序继续运行。

然后，将 `UF2` 固件上传到新挂载的卷中。

> Note: 还有其他上传二进制文件的方式。例如，你也可以通过 SWD 直接复制二进制文件，而不必通过已挂载的卷手动上传。

上传固件之后，你会立即命中入口点断点：

```shell
(lldb) continue
Process 1 resuming
[rp2350.cm0] external reset detected
[rp2350.cm1] external reset detected
Process 1 stopped
* thread #1, stop reason = breakpoint 1.2
    frame #0: 0x20000d70 Application`Application_main at Application.swift:0
-> 1   	//===----------------------------------------------------------------------===//
   2   	//
   3   	// This source file is part of the Swift open source project
   4   	//
   5   	// Copyright (c) 2024 Apple Inc. and the Swift project authors.
   6   	// Licensed under Apache License v2.0 with Runtime Library Exception
   7   	//
note: This address is not associated with a specific line of code. This may be due to compiler optimizations.
Target 0: (Application) stopped.
(lldb) continue
Process 1 resuming
Process 1 stopped
* thread #1, stop reason = breakpoint 1.1
    frame #0: 0x20000bb8 Application`static Application.main() at Application.swift:104:5
   101 	@main
   102 	struct Application {
   103 	  static func main() {
-> 104 	    enableInterfaces()
   105 	    let controller = I2CController(i2c0SclPin: i2c0SclPin, i2c0SdaPin: i2c0SdaPin)
   106 	    let memory = MemoryI2CDevice(i2c1SclPin: i2c1SclPin, i2c1SdaPin: i2c1SdaPin)
   107 	
Target 0: (Application) stopped.
(lldb)  
```

### 调查第二个 bug
现在把注意力转向第二个 bug。如果你输入 `continue`，会发现代码没有崩溃，但 LED 并没有亮，所以仍然有地方不对劲。代码很可能卡在了某个地方。

使用 Control + C（`^C`）或 `process interrupt` 中断代码：

```shell
(lldb) continue
Process 1 resuming
(lldb) process interrupt
Process 1 stopped
* thread #2, stop reason = signal SIGINT
    frame #0: 0x000000da
->  0xda: ldr    r0, [r4, #0x50]
    0xdc: lsrs   r0, r0, #0x1
    0xde: blo    0xd8
    0xe0: ldr    r0, [r4, #0x58]
Target 0: (Application) stopped.
(lldb) thread sel 1
* thread #1
    frame #0: 0x20002dce Application`generic specialization <serialized, RP2350.I2C0.IC_STATUS> of MMIO.Register.init(unsafeAddress: Swift.UInt) -> MMIO.Register<τ_0_0> at <compiler-generated>:0
note: This address is not associated with a specific line of code. This may be due to compiler optimizations.
(lldb) bt
* thread #1
  * frame #0: 0x20002dce Application`generic specialization <serialized, RP2350.I2C0.IC_STATUS> of MMIO.Register.init(unsafeAddress: Swift.UInt) -> MMIO.Register<τ_0_0> at <compiler-generated>:0
    frame #1: 0x200048de Application`RP2350.I2C0.ic_status.getter : MMIO.Register<RP2350.I2C0.IC_STATUS> at @__swiftmacro_6RP23504I2C0V9ic_status13RegisterBlockfMa_.swift:6:15
    frame #2: 0x200031dc Application`closure #1 () -> Swift.Bool in Application.MemoryI2CDevice.receiveBytesToMemory() -> () at MemoryI2CDevice.swift:71:18
    frame #3: 0x200022ec Application`Application.waitForCondition(() -> Swift.Bool) -> () at I2C.swift:51:8
    frame #4: 0x20003194 Application`Application.MemoryI2CDevice.receiveBytesToMemory() -> () at MemoryI2CDevice.swift:70:9
    frame #5: 0x20000c18 Application`static Application.Application.main() -> () at Application.swift:120:12
    frame #6: 0x20000d6c Application`static Application.Application.$main() -> () at <compiler-generated>:0
    frame #7: 0x20000d78 Application`Application_main at Application.swift:0
    frame #8: 0x200053f6 Application`reset at Support.c:92:19
    frame #9: 0x000002f4
(lldb) frame sel 3
frame #3: 0x200022ec Application`Application.waitForCondition(() -> Swift.Bool) -> () at I2C.swift:51:8
   48  	@inline(__always)
   49  	func waitForCondition(_ cond: () -> Bool) {
   50  	  while true {
-> 51  	    if cond() { return }
   52  	    nop()
   53  	  }
   54  	}
```

> Note: 这一次中断程序时，你可能会停在不同的位置，因为开发板在不断地循环执行某些指令。不过，从第 3 帧开始，所有内容看起来应当都差不多。

看起来调试器停在了一段与 I2C 相关的代码中。查看第 3 帧，你会发现它正在 `MemoryI2CDevice.swift` 内部等待某个条件。而查看第 `#4` 帧，你会发现 `i2c1` 存储器外设正在尝试将字节接收到存储器中（`Application.MemoryI2CDevice.receiveBytesToMemory()`）。

由此可以得出结论：`I2C` 传输（在主机 `i2c0` 与模拟存储设备 `i2c1` 之间）在某处卡住了。现在正是尝试 SVD2LLDB 功能的好时机。如果你已经安装了它，请加载 `swift-embedded-examples` 仓库中的 `SVD` 文件：

```shell
(lldb) svd load path/to/swift-embedded-examples/Tools/SVDs/rp235x.patched.svd // or rp2040 equivalent
Loaded SVD file: “rp235x.patched.svd”.
(lldb)
```

> Note: SVD 文件（System View Description，系统视图描述）是对微控制器外设和寄存器的 XML 描述。SVD2LLDB 和 Swift MMIO 等调试工具会使用它，以便于人类阅读的方式显示具名的寄存器字段和内存映射 I/O。

通过查看相关寄存器（`i2c0` 写入的目标地址寄存器，以及 `i2c1` 监听的地址寄存器），检查所配置的 I2C 地址：
```shell
(lldb) svd info i2c0.ic_tar
I2C0.IC_TAR:
  Description:                     Note: If the software or application is aware that the DW_apb_i2c is not using the TAR address for the pending commands in the Tx FIFO, then it is possible to update the TAR address even while the Tx FIFO has entries (IC_STATUS[2]= 0). - It is not necessary to perform any write to this register if DW_apb_i2c is enabled as an I2C slave only.
  Address:     0x0000_0000_4009_0004
  Bit Width:   32
  Reset Value: 0x0000_0055
  Reset Mask:  0xffff_ffff
  Fields:      [SPECIAL, GC_OR_START, IC_TAR]
(lldb) svd info i2c1.ic_sar
I2C1.IC_SAR:
  Description: I2C Slave Address Register
  Address:     0x0000_0000_4009_8008
  Bit Width:   32
  Reset Value: 0x0000_0055
  Reset Mask:  0xffff_ffff
  Fields:      [IC_SAR]
(lldb) 
```

使用 `svd read` 命令读取这些寄存器：
```shell
(lldb) svd read i2c0.ic_tar
RP2350:
  I2C0:
    IC_TAR: 0x0000_0043
(lldb) svd read i2c1.ic_sar
RP2350:
  I2C1:
    IC_SAR: 0x0000_0055
```

这里可以明显看出差异：`i2c0` 的目标地址是 `0x43`，而 `i2c1` 保持着它的复位值 `0x55`。现在最好查看一下 `MemoryI2CDevice.swift`，确认 `i2c1` 本应监听哪个值：

```swift
    // Set peripheral address
    i2c1.ic_sar.write { w in
        w.storage = 0x42
    }
```

看起来 `i2c1` 本应监听 `0x42`。因此，问题的一部分可能是由于 `i2c0` 的目标地址 `0x43` 与 `i2c1` 本应使用的监听地址 `0x42` 不匹配造成的。不过，如前所述，`i2c1` 当前被设置为 `0x55`，所以可能还存在另一个 bug。

在处理最后一个 bug 之前，先在 `Application.swift` 中将 I2C 目标地址改为 `0x42`：
```swift
    // Configure I2C target (address of memory)
    controller.configBus(targetPeripheral: 0x42)
```

或者，也可以将 `i2c1` 的地址改为 `0x43`，或者将两个地址都改为你自选的值。

然后重新构建，并按照同样的步骤烧录固件。

### 查找并修复最后一个 bug
如果你修改了目标地址，行为并没有变化：

```shell
(lldb) thread sel 1
* thread #1
    frame #0: 0x20001b88 Application`generic specialization <Swift.UnsafeMutablePointer<Swift.UInt32>> of Swift.Optional.unsafelyUnwrapped.getter : τ_0_0 at <compiler-generated>:0
note: This address is not associated with a specific line of code. This may be due to compiler optimizations.
(lldb) bt
* thread #1
  * frame #0: 0x20001b88 Application`generic specialization <Swift.UnsafeMutablePointer<Swift.UInt32>> of Swift.Optional.unsafelyUnwrapped.getter : τ_0_0 at <compiler-generated>:0
    frame #1: 0x200019e2 Application`generic specialization <RP2350.I2C0.IC_STATUS> of MMIO.Register.pointer.getter : Swift.UnsafeMutablePointer<τ_0_0.Raw.Storage> at Register.swift:180:43
    frame #2: 0x20000ae8 Application`generic specialization <RP2350.I2C0.IC_STATUS> of MMIO.Register.read() -> τ_0_0.Read at Register.swift:216:49
    frame #3: 0x200031e0 Application`closure #1 () -> Swift.Bool in Application.MemoryI2CDevice.receiveBytesToMemory() -> () at MemoryI2CDevice.swift:71:28
    frame #4: 0x200022ec Application`Application.waitForCondition(() -> Swift.Bool) -> () at I2C.swift:51:8
    frame #5: 0x20003194 Application`Application.MemoryI2CDevice.receiveBytesToMemory() -> () at MemoryI2CDevice.swift:70:9
    frame #6: 0x20000c18 Application`static Application.Application.main() -> () at Application.swift:120:12
    frame #7: 0x20000d6c Application`static Application.Application.$main() -> () at <compiler-generated>:0
    frame #8: 0x20000d78 Application`Application_main at Application.swift:0
    frame #9: 0x200053f6 Application`reset at Support.c:92:19
    frame #10: 0x000002f4
(lldb) svd load /Users/cmd/Downloads/swift-embedded-examples/Tools/SVDs/rp235x.patched.svd
Loaded SVD file: “rp235x.patched.svd”.
(lldb) svd read i2c0.ic_tar                                                                                                                                                                    RP2350:
  I2C0:
    IC_TAR: 0x0000_0042
(lldb) svd read i2c1.ic_sar
RP2350:
  I2C1:
    IC_SAR: 0x0000_0055
```

前文提到可能存在不止一个问题。现在是时候检查其他相关的 I2C MMIO 寄存器了。

此时，请查阅你的开发板的数据手册（[RP2040 数据手册 - 4.3.17 节](https://pip-assets.raspberrypi.com/categories/814-rp2040/documents/RP-008371-DS-1-rp2040-datasheet.pdf) / [RP2350 数据手册 - 12.2.17 节](https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008373-DS-2-rp2350-datasheet.pdf)）。

找到 `IC_CON`，即 I2C 控制寄存器。它是负责 I2C 接口配置的主寄存器，也是数据手册中 I2C 寄存器列表里的第一个寄存器。

```shell
(lldb) svd info i2c0.IC_CON
I2C0.IC_CON:
  Description:                     Read/Write Access: - bit 10 is read only. - bit 11 is read only - bit 16 is read only - bit 17 is read only - bits 18 and 19 are read only.
  Address:     0x0000_0000_4009_0000
  Bit Width:   32
  Reset Value: 0x0000_0065
  Reset Mask:  0xffff_ffff
  Fields:      [STOP_DET_IF_MASTER_ACTIVE, RX_FIFO_FULL_HLD_CTRL, TX_EMPTY_CTRL, STOP_DET_IFADDRESSED, IC_SLAVE_DISABLE, IC_RESTART_EN, IC_10BITADDR_MASTER, IC_10BITADDR_SLAVE, SPEED, MASTER_MODE]
(lldb) svd info i2c1.IC_CON
I2C1.IC_CON:
  Description:                     Read/Write Access: - bit 10 is read only. - bit 11 is read only - bit 16 is read only - bit 17 is read only - bits 18 and 19 are read only.
  Address:     0x0000_0000_4009_8000
  Bit Width:   32
  Reset Value: 0x0000_0065
  Reset Mask:  0xffff_ffff
  Fields:      [STOP_DET_IF_MASTER_ACTIVE, RX_FIFO_FULL_HLD_CTRL, TX_EMPTY_CTRL, STOP_DET_IFADDRESSED, IC_SLAVE_DISABLE, IC_RESTART_EN, IC_10BITADDR_MASTER, IC_10BITADDR_SLAVE, SPEED, MASTER_MODE]
```

请记住，这些寄存器的复位值是 0x65——这可以帮助你判断寄存器是被修改过，还是仍处于默认值。数据手册中也注明了这个值。

由于这是一个包含多个字段的复杂寄存器，非常适合使用 SVD2LLDB 的 `decode` 命令。借助它，你可以读取寄存器，并以美观、直观的方式显示其值：

```shell
(lldb) svd decode i2c0.IC_CON --read --visual
I2C0.IC_CON: 0x0000_0063

                               ╭╴SPEED
                             ╭╴IC_10BITADDR_MASTER
                           ╭╴IC_SLAVE_DISABLE
                         ╭╴TX_EMPTY_CTRL
                       ╭╴STOP_DET_IF_MASTER_ACTIVE
                       ┴ ┴ ┴ ┴ ┴─
0b00000000000000000000000001100011
                        ┬ ┬ ┬ ┬  ┬
                        ╰╴RX_FIFO_FULL_HLD_CTRL
                          ╰╴STOP_DET_IFADDRESSED
                            ╰╴IC_RESTART_EN
                              ╰╴IC_10BITADDR_SLAVE
                                 ╰╴MASTER_MODE

[10:10] STOP_DET_IF_MASTER_ACTIVE 0x0
[9:9]   RX_FIFO_FULL_HLD_CTRL     0x0 (DISABLED)
[8:8]   TX_EMPTY_CTRL             0x0 (DISABLED)
[7:7]   STOP_DET_IFADDRESSED      0x0 (DISABLED)
[6:6]   IC_SLAVE_DISABLE          0x1 (SLAVE_DISABLED)
[5:5]   IC_RESTART_EN             0x1 (ENABLED)
[4:4]   IC_10BITADDR_MASTER       0x0 (ADDR_7BITS)
[3:3]   IC_10BITADDR_SLAVE        0x0 (ADDR_7BITS)
[2:1]   SPEED                     0x1 (STANDARD)
[0:0]   MASTER_MODE               0x1 (ENABLED)
(lldb) svd decode i2c1.IC_CON --read --visual
I2C1.IC_CON: 0x0000_0065

                               ╭╴SPEED
                             ╭╴IC_10BITADDR_MASTER
                           ╭╴IC_SLAVE_DISABLE
                         ╭╴TX_EMPTY_CTRL
                       ╭╴STOP_DET_IF_MASTER_ACTIVE
                       ┴ ┴ ┴ ┴ ┴─
0b00000000000000000000000001100101
                        ┬ ┬ ┬ ┬  ┬
                        ╰╴RX_FIFO_FULL_HLD_CTRL
                          ╰╴STOP_DET_IFADDRESSED
                            ╰╴IC_RESTART_EN
                              ╰╴IC_10BITADDR_SLAVE
                                 ╰╴MASTER_MODE

[10:10] STOP_DET_IF_MASTER_ACTIVE 0x0
[9:9]   RX_FIFO_FULL_HLD_CTRL     0x0 (DISABLED)
[8:8]   TX_EMPTY_CTRL             0x0 (DISABLED)
[7:7]   STOP_DET_IFADDRESSED      0x0 (DISABLED)
[6:6]   IC_SLAVE_DISABLE          0x1 (SLAVE_DISABLED)
[5:5]   IC_RESTART_EN             0x1 (ENABLED)
[4:4]   IC_10BITADDR_MASTER       0x0 (ADDR_7BITS)
[3:3]   IC_10BITADDR_SLAVE        0x0 (ADDR_7BITS)
[2:1]   SPEED                     0x2 (FAST)
[0:0]   MASTER_MODE               0x1 (ENABLED)
(lldb)
```

> Note: 你也可以使用 LLDB 的 `memory read` 命令手动读取寄存器，并将其值作为参数传入。更多信息请运行 `svd decode --help`。

看起来 `i2c0` 接口已被正确初始化，而 `i2c1` 的寄存器似乎根本没有被配置，仍保持着复位值。这很可能就是读取操作停滞的原因。为了弄清楚这究竟是如何发生的，请仔细查看 `MemoryI2CDevice.swift` 以及负责 I2C 总线配置的函数：

```swift
class MemoryI2CDevice {
    ...

    init(i2c1SclPin: UInt32, i2c1SdaPin: UInt32, address: UInt32, enableInternalPullUp: Bool) {
        self.address = address
        configureI2CPin(i2c1SdaPin, enableInternalPullUp: enableInternalPullUp)
        configureI2CPin(i2c1SclPin, enableInternalPullUp: enableInternalPullUp)
        enableI2C()
        configBus()
    }

    private func enableI2C() {
         i2c1.ic_enable.write { w in w.storage = 1 }
    }

    private func disableI2C() {
         i2c1.ic_enable.write { w in w.storage = 0 }
    }

    private func configBus() {
        // Configure I2C0 as CONTROLLER

        // Config as peripheral
        i2c1.ic_con.write { w in
            w.raw.master_mode = 0
            w.raw.speed = 1
            w.raw.ic_restart_en = 1
            w.raw.ic_slave_disable = 0
        }

        // Set peripheral address
        i2c1.ic_sar.write { w in
            w.storage = address
        }
    }
}
```

乍一看，这段代码似乎没什么问题——先启用 I2C 总线，然后使用 `configBus()` 对其进行配置。在 `configBus` 上设置一个断点并重新运行应用，看看这次写入是否真的失败了。

> Note: 你可以通过重复烧录流程来重新运行程序，也可以将核心的 `pc`（程序计数器）和 `sp`（栈指针）寄存器修改为向量表中设定的复位值。你不一定需要再次烧录应用程序，因为它已经在内存中了。

```
(lldb) break set --hardware --name MemoryI2CDevice.configBus
Breakpoint 5: where = Application`MemoryI2CDevice.configBus() + 18 at MemoryI2CDevice.swift:56:14, address = 0x20003062
[rp2350.cm0] external reset detected
[rp2350.cm1] external reset detected
Process 1 stopped
* thread #1, stop reason = breakpoint 5.1
    frame #0: 0x20003062 Application`Application.MemoryI2CDevice.configBus() -> () at MemoryI2CDevice.swift:55:14
   52  	    // Configure I2C0 as CONTROLLER
   53  	
   54  	    // Config as peripheral
-> 55  	    i2c1.ic_con.write { w in
   56  	      w.raw.master_mode = 0
   57  	      w.raw.speed = 1
   58  	      w.raw.ic_restart_en = 1
(lldb)
```

现在你已经进入了 `configBus()` 函数。在写入之前检查 IC_CON 的值：

```
(lldb) svd read i2c1.ic_con
RP2350:
  I2C1:
    IC_CON: 0x0000_0065
```

单步跳过寄存器写入操作，并检查新值是否已写入：

```
(lldb) next
Process 1 stopped
* thread #1, stop reason = step over
    frame #0: 0x20003080 Application`Application.MemoryI2CDevice.configBus() -> () at MemoryI2CDevice.swift:63:9
   60  	    }
   61  	
   62  	    // Set peripheral address
-> 63  	    i2c1.ic_sar.write { w in
   64  	      w.storage = address
   65  	    }
   66  	  }
Target 0: (Application) stopped.
(lldb) svd read i2c1.ic_con
RP2350:
  I2C1:
    IC_CON: 0x0000_0065
```

你可以看到什么都没有改变。因此，问题出在这次寄存器写入上——不知为何，这个值根本没有被写入寄存器。此时，最好再查阅一下数据手册，问问自己：*“我们是不是写错了？”*。

> 根据数据手册，IC_CON 寄存器的描述如下：
> 只有在 DW_apb_i2c 被禁用时（对应于 IC_ENABLE[0] 寄存器被置为 0）才能写入该寄存器。在其他时候写入不会产生任何效果。

这一定就是问题所在，因为它与症状相符！由此可见，之所以无法写入该寄存器，是因为你在 `MemoryI2CDevice.swift` 中配置 `i2c1` 接口时，该接口并没有被禁用：

```swift
    init(i2c1SclPin: UInt32, i2c1SdaPin: UInt32, address: UInt32, enableInternalPullUp: Bool) {
        self.address = address
        configureI2CPin(i2c1SdaPin, enableInternalPullUp: enableInternalPullUp)
        configureI2CPin(i2c1SclPin, enableInternalPullUp: enableInternalPullUp)
        // ❌ Before
        // enableI2C()
        // configBus()

        // ✅ After
        disableI2C()
        configBus()
        enableI2C()
    }
```

因此，你必须先调用 `disableI2C()`，然后再配置总线。主机端的 `i2c0` 接口在 `I2CController.swift` 中已经这样做了，这就是它从一开始就被正确配置的原因。

应用这最后一处修复之后，程序就应当完全修好了。好极了！
