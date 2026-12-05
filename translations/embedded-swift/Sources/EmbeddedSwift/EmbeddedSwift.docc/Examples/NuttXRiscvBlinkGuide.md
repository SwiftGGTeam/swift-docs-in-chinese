# 在 QEMU 中让 NuttX RTOS 上的 LED 闪烁

@Metadata {
    @CallToAction(url: "https://github.com/swiftlang/swift-embedded-examples/tree/main/nuttx-riscv-blink", purpose: download, label: "Open on GitHub")
}

在 RISC-V QEMU 目标上模拟运行 Apache NuttX RTOS，并在其上运行一个让 LED 闪烁的 Swift 程序。

## 概述

本示例演示了如何用 Swift 构建一个 NuttX 应用程序，并使用 CMake 来驱动 NuttX 和 NuttX-apps 基于 Makefile 的构建系统。Swift 代码实现了 `leds_swift` 这个 NuttX 示例应用，它会生成一个后台任务，循环点亮模拟开发板上的用户 LED。本示例的目标是 `rv-virt` QEMU 开发板，因此不需要任何实体硬件。

Swift 代码提供了 `leds_swift_main` 入口点，当你在 NuttX shell（NSH）中运行 `leds_swift` 命令时，NuttX 会调用它。它会启动一个用 C 实现的后台任务 `led_daemon`，由该任务循环点亮 LED：

```swift
@_cdecl("leds_swift_main")
public func cMain(
  _ argc: Int32, _ argv: UnsafeMutablePointer<UnsafeMutablePointer<Int8>?>
) -> Int32 {
  let ret = task_create(
    "led_daemon",
    LEDS_PRIORITY,
    LEDS_STACKSIZE,
    led_daemon,
    nil)

  if ret < 0 {
    print("leds_main: ERROR: Failed to start led_daemon")
    return ret
  }

  print("leds_main: led_daemon started")
  return 0
}
```

## 安装依赖

安装以下工具：

- [NuttX](https://github.com/apache/nuttx) 和 [NuttX-apps](https://github.com/apache/nuttx-apps)——CMake 构建会自动获取它们，因此无需克隆。
- [kconfig-frontends](https://bitbucket.org/nuttx/tools)
- [CMake](https://cmake.org/download/)
- [QEMU](https://www.qemu.org/)
- [RISC-V GNU 工具链](https://github.com/riscv-collab/riscv-gnu-toolchain/releases)

## 安装 Swift

按照 <doc:InstallEmbeddedSwift> 中的说明安装支持嵌入式 Swift 的最新 Swift 开发快照。运行 `swift --version` 来确认安装是否成功——它会报告“6.2-dev”或更新的开发快照。需要 Swift 6.1 或更高版本。

## 构建项目

进入示例目录，为 `rv-virt` 开发板配置构建，并启用 `leds_swift` 示例：

```shell
$ cd nuttx-riscv-blink
$ cmake -B build -GNinja -DBOARD_CONFIG=rv-virt:leds_swift
```

构建项目：

```shell
$ cmake --build build
```

## 在 QEMU 中运行

在 QEMU 中运行生成的 `nuttx.elf` 二进制文件：

```shell
$ qemu-system-riscv32 \
    -semihosting \
    -M virt,aclint=on \
    -cpu rv32 -smp 8 \
    -bios none \
    -kernel build/nuttx.elf -nographic
```

在 NuttX shell 提示符下，运行 `leds_swift` 命令：

```console
NuttShell (NSH) NuttX-12.7.0
nsh> leds_swift
leds_main: led_daemon started

led_daemon (pid# 4): Running
led_daemon: Opening /dev/userleds
led_daemon: Supported LEDs 0x7
led_daemon: LED set 0x1
board_userled: LED 1 set to 1
board_userled: LED 2 set to 0
board_userled: LED 3 set to 0
```

模拟的 LED 会按照二进制计数的模式循环点亮。按 `Ctrl-a x` 退出 QEMU。

## 尝试其他 CMake target

该项目的 `CMakeLists.txt` 提供了几个额外的 target：

```shell
$ cmake -B build -DLIST_ALL_BOARDS=ON | less  # list all supported boards
$ cmake --build build -t distclean            # clean the NuttX build
$ cmake --build build -t nuttx-libs           # export NuttX as a library
```
