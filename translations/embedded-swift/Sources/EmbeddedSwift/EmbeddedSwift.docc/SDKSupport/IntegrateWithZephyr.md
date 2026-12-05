# 与 Zephyr RTOS SDK 集成

将 Swift 与 Zephyr RTOS 集成，用于嵌入式系统开发。

## 概述

[Zephyr](https://www.zephyrproject.org/) 是一款面向嵌入式系统的开源 RTOS，由 Linux 基金会赞助。由于它的构建系统主要依赖 CMake，因此可以很容易地与嵌入式 Swift 集成使用。

本文档概述了如何为模拟的 ARM Cortex M0 搭建一个 Swift 与 Zephyr 结合的项目，并顺带讲解几个关键概念。不过，如果需要一个在真实硬件上运行的完整示例，请参阅 [nrfx-blink-sdk](https://github.com/swiftlang/swift-embedded-examples/tree/main/nrfx-blink-sdk) 项目，它与 nRF 及其他开发板兼容。

## 目标架构兼容性

Zephyr [支持相当多的目标架构](https://docs.zephyrproject.org/latest/introduction/index.html)，但并非所有架构都受嵌入式 Swift 支持。下表概述了 Zephyr 支持且 Swift 也支持的架构，以及应使用的正确目标三元组：

| 架构 | 详细信息             | Swift 三元组               |
|--------------|---------------------|-----------------------------|
| ARMv6-M      | Cortex M0, M0+, M1  | armv6m-none-none-eabi      |
| ARMv7-M      | Cortex M3           | armv7-none-none-eabi       |
| ARMv7-EM     | Cortex M4/M4F, M7   | armv7em-none-none-eabi     |
| ARMv8-M      | Cortex M23-85       | armv8m.main-none-none-eabi |
| Intel        | 32 位 (i686)       | i686-unknown-none-elf      |
| Intel        | 64 位 (x86_64)     | x86_64-unknown-none-elf    |
| RISC-V       | 32 位              | riscv32-none-none-eabi     |
| RISC-V       | 64 位              | riscv64-none-none-eabi     |

## 配置 Zephyr

在搭建与 Zephyr 配合使用的 Swift 项目之前，你需要按照[入门指南](https://docs.zephyrproject.org/latest/develop/getting_started/index.html)配置好依赖和 Zephyr 工作区。无论你使用哪个平台（macOS 或 Linux），在开始集成 Swift 之前，都要确保能够无错误地构建 blinky 示例：

```bash
cd ~/zephyrproject/zephyr
west build -p always -b reel_board samples/basic/blinky
```

默认情况下，调用 `west init` 时会检出 Zephyr 源代码的 `main` 修订版本，其中包含预发布和开发中的变更，可能会带来不稳定性和不断变化的 API，这并不理想。要检出 Zephyr 的特定发布版本，请使用以下命令：

```bash
cd ~/zephyrproject/zephyr
git checkout v4.1.0
west update
west packages pip --install

# For older versions of Zephyr (pre 4.1.0), use:
pip install -r ~/zephyrproject/zephyr/scripts/requirements.txt
```

关于当前版本和 LTS 版本的更多信息，请参阅 [Zephyr Releases](https://docs.zephyrproject.org/latest/releases/index.html) 页面。

## 配置项目

配置好 Zephyr 后，下一步是搭建一个包含以下文件的项目：

```plain
SwiftZephyrProject/src/BridgingHeader.h
SwiftZephyrProject/src/Main.swift
SwiftZephyrProject/src/Stubs.c
SwiftZephyrProject/CMakeLists.txt
SwiftZephyrProject/prj.conf
```

这些是构建 Zephyr 项目所需的最少文件。按照惯例，源文件应放在 src/ 子目录中，但这不是硬性要求。此外，即使 `prj.conf` 为空也必须存在，否则项目无法构建。

在 `src/BridgingHeader.h` 中添加以下内容：

```c
#pragma once

#include <autoconf.h>
#include <zephyr/kernel.h>
```

`src/Main.swift` 文件必须包含一个 `static func main()`，如下所示：

```swift
@main
struct Main {
  static func main() {
    print("Hello Zephyr from Swift!")

    while true {
      k_msleep(1000)
      print("Loop")
    }
  }
}
```

由于嵌入式 Swift 要求定义 `posix_memalign`，请在 `src/Stubs.c` 中添加以下内容来定义它：

```c
#include <stdlib.h>
#include <errno.h>

void *aligned_alloc(size_t alignment, size_t size);

// Embedded Swift currently requires posix_memalign, but the C libraries in the
// Zephyr SDK do not provide it. Let's implement it and forward the calls to
// aligned_alloc(3).
int
posix_memalign(void **memptr, size_t alignment, size_t size)
{
  void *p = aligned_alloc(alignment, size);
  if (p) {
    *memptr = p;
    return 0;
  }

  return errno;
}
```

最后，在 `prj.conf` 中添加下面这一行，使 `print()` 语句的输出发送到 stdout：

```conf
CONFIG_STDOUT_CONSOLE=y
```

### 配置 CMakeLists.txt

`CMakeLists.txt` 的配置更加繁琐复杂，因为必须为 Swift 指定 target、编译标志和库链接。首先是一些初始配置和标志：

```cmake
cmake_minimum_required(VERSION 3.29)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})

# Enable "wmo" as needed by Embedded Swift
set(CMAKE_Swift_COMPILATION_MODE wholemodule)

# Create a new project called "SwiftZephyrProject" and enable "Swift" as a supported language
project(SwiftZephyrProject Swift)
```

接下来，将编译器目标设置为你要构建的架构。本示例使用 `armv6m-none-none-eabi`，它与 [Cortex-M0](https://docs.zephyrproject.org/latest/boards/qemu/cortex_m0/doc/index.html) 兼容，我们会在后面的步骤中为其编译。如果你面向的是其他架构，请参阅 [Zephyr 目标架构兼容性](#目标架构兼容性)，了解应使用哪个目标三元组。

```cmake
# Use the armv6m-none-none-eabi target triple for Swift
set(CMAKE_Swift_COMPILER_TARGET armv6m-none-none-eabi)
```

设置目标三元组之后，还需要定义一些额外的 Swift 编译器标志。

```cmake
# Set global Swift compiler flags
add_compile_options(
    # Enable Embedded Swift
    "$<$<COMPILE_LANGUAGE:Swift>:SHELL:-enable-experimental-feature Embedded>"

    # Enable function sections to enable dead code stripping on elf
    "$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xfrontend -function-sections>"

    # Use software floating point operations matching GCC
    "$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xcc -mfloat-abi=soft>"

    # Use compacted C enums matching GCC
    "$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xcc -fshort-enums>"

    # Disable PIC
    "$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xcc -fno-pic>"

    # Disable PIE
    "$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xcc -fno-pie>"

    # Add Libc include paths
    "$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xcc -I -Xcc ${ZEPHYR_SDK_INSTALL_DIR}/arm-zephyr-eabi/picolibc/include>"
)
```

- NOTE: 对于支持硬件浮点的 ARM CPU（例如 Cortex-M4F 和 Cortex-M7），可能需要将 `-mfloat-abi=soft` 标志改为 `-mfloat-abi=hard`。对于 Intel 和 RISC-V 等非 ARM 架构，不需要这个标志和 `-fshort-enums` 标志。

还可以（可选地）导入相当多的其他 Zephyr 标志，以获取 Zephyr 的头文件搜索路径以及 `-mcpu`、`mthumb`、`-mabi` 等标志：

```cmake
# Import TOOLCHAIN_C_FLAGS from Zephyr as -Xcc flags
foreach(flag ${TOOLCHAIN_C_FLAGS})
    # Skip flags that are not known to swiftc
    string(FIND "${flag}" "-imacro" is_imacro)
    string(FIND "${flag}" "-mfp16-format" is_mfp16)
    if(NOT is_imacro EQUAL -1 OR NOT is_mfp16 EQUAL -1)
        continue()
    endif()

    add_compile_options("$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xcc ${flag}>")
endforeach()
```

接下来，添加下面的代码块，自动获取 Zephyr 的编译标志（例如 `-D__ZEPHYR__=1` 和 `-DKERNEL`），并将其设置为 Swift 编译器的定义。要成功构建与 Zephyr 配合使用的 Swift 代码，这一步是必需的：

```cmake
# Add definitions from Zephyr to -Xcc flags
get_target_property(ZEPHYR_DEFINES zephyr_interface INTERFACE_COMPILE_DEFINITIONS)
if(ZEPHYR_DEFINES)
    foreach(flag ${ZEPHYR_DEFINES})
        # Ignore expressions like "$<SOMETHING>"
        string(FIND "${flag}" "$<" start_of_expression)
        if(NOT start_of_expression EQUAL -1)
            continue()
        endif()

        add_compile_options("$<$<COMPILE_LANGUAGE:Swift>:SHELL:-Xcc -D${flag}>")
    endforeach()
endif()
```

最后，配置 target、库以及额外的编译选项：

```cmake
target_sources(app PRIVATE src/Stubs.c)

# The Swift code providing "main" needs to be in an OBJECT library (instead of STATIC library) to make sure it actually gets linker.
# A STATIC library would get dropped from linking because Zephyr provides a default weak empty main definition.
add_library(app_swift OBJECT src/Main.swift)

add_dependencies(app_swift syscall_list_h_target)
target_compile_options(app_swift PRIVATE
    -parse-as-library

    -Osize

    -Xfrontend -disable-stack-protector

    # FIXME: add dependency on BridgingHeader.h
    -import-bridging-header ${CMAKE_CURRENT_LIST_DIR}/src/BridgingHeader.h
)

# Copy include paths from C target to Swift target
target_include_directories(app_swift PRIVATE
    "$<TARGET_PROPERTY:app,INCLUDE_DIRECTORIES>"
)

# Link the Swift target into the primary target
target_link_libraries(app PRIVATE app_swift)
```

### 构建与运行

要构建项目，请先确保已载入 Zephyr 工作区的环境：

```bash
source ~/zephyrproject/.venv/bin/activate
```

运行以下命令，用 CMake 配置项目：

```console
(.venv)> cmake -B build -G Ninja -DBOARD=qemu_cortex_m0 -DUSE_CCACHE=0 .
Loading Zephyr default modules (Zephyr base (cached)).
...
-- Configuring done (7.6s)
-- Generating done (0.2s)
-- Build files have been written to: ~/SwiftZephyrProject/build
```

然后，就可以使用 `cmake --build` 构建项目：

```console
(.venv)> cmake --build build
[1/135] Preparing syscall dependency handling

[2/135] Generating include/generated/zephyr/version.h
-- Zephyr version: 4.1.0 (~/zephyrproject/zephyr), build: v4.1.0
[130/135] Linking C executable zephyr/zephyr_pre0.elf
~/zephyr-sdk-0.17.0/arm-zephyr-eabi/bin/../lib/gcc/arm-zephyr-eabi/12.2.0/../../../../arm-zephyr-eabi/bin/ld.bfd: warning: orphan section `.swift_modhash' from `app/libapp.a(Main.swift.obj)' being placed in section `.swift_modhash'
[135/135] Linking C executable zephyr/zephyr.elf
~/zephyr-sdk-0.17.0/arm-zephyr-eabi/bin/../lib/gcc/arm-zephyr-eabi/12.2.0/../../../../arm-zephyr-eabi/bin/ld.bfd: warning: orphan section `.swift_modhash' from `app/libapp.a(Main.swift.obj)' being placed in section `.swift_modhash'
Memory region         Used Size  Region Size  %age Used
           FLASH:       14674 B       256 KB      5.60%
             RAM:        4032 B        16 KB     24.61%
        IDT_LIST:          0 GB        32 KB      0.00%
Generating files from ~/SwiftZephyrProject/build/zephyr/zephyr.elf for board: qemu_cortex_m0
```

最后，要在 qemu 模拟器中运行该示例，请使用 `ninja run`：

```console
(.venv)> ninja -C build run
ninja: Entering directory `build'
[0/1] To exit from QEMU enter: 'CTRL+a, x'[QEMU] CPU: cortex-m0
*** Booting Zephyr OS build v4.1.0 ***
Hello Zephyr from Swift!
Loop
Loop
Loop
```

恭喜，现在你有了一个借助 Zephyr 运行的 Swift 项目！

## 集成 West

到目前为止，我们搭建的项目在只使用 CMake 和 Ninja 时完全可以正常工作。不过，项目还可以与 West 集成，它是 Zephyr 项目使用的官方命令行工具。要使用 `west`，首先在项目根目录添加一个 `west.yml` 文件：

```yml
manifest:
  remotes:
    - name: zephyrproject-rtos
      url-base: https://github.com/zephyrproject-rtos

  projects:
    - name: zephyr
      remote: zephyrproject-rtos
      revision: v4.1.0
      import:
        name-allowlist:
          - cmsis  # required by the ARM port
          - hal_nordic  # required by Nordic-based boards, such as nrf52840dk/nrf52840
```

- 建议将 `revision` 设置为 Zephyr 的某个带标签的版本，而不是总是获取 main 修订版本，因为后者的 API 可能会变化。
- 另外请注意，根据你所面向的架构，你可能需要向 `name-allowlist` 添加更多或不同的 target，这在 CI 中编译项目时获取所需依赖很有用。关于为 Zephyr 配置 CI 的示例，请参阅 [swift-embedded-examples 中的 Zephyr 工作流](https://github.com/swiftlang/swift-embedded-examples/blob/main/.github/workflows/build-zephyr.yml)。

接下来，设置 `ZEPHYR_BASE` 环境变量，告诉 `west` Zephyr 工作区所在的位置：

```bash
(.venv)> export ZEPHYR_BASE=~/zephyrproject/zephyr
```

如果需要，甚至可以在 `~/.bashrc` 或 `~/.zshrc` 中把它设置为该用户的全局环境变量。

这样一来，就可以运行 `west` 命令来构建和运行项目，而不必使用 `cmake` 和 `ninja`：

```bash
(.venv)> west build -b qemu_cortex_m0 . -p always
...
(.venv)> west build -t run
-- west build: running target run
[0/1] To exit from QEMU enter: 'CTRL+a, x'[QEMU] CPU: cortex-m0
*** Booting Zephyr OS build v4.1.0 ***
Hello Zephyr from Swift!
Loop
Loop
Loop
Loop
```

这种配置可能也更受欢迎，因为还可以使用 `west flash`，从而不必手动调用烧录工具。

如果要为 `nrf52840dk/nrf52840` 这样的真实物理开发板编译固件，只要安装了 SEGGER J-Link 主机工具，`west flash` 就能正常工作。以 [nrfx-blink-sdk](../../../../nrfx-blink-sdk/) 项目为例：

```console
> cd nrfx-blink-sdk
> source ~/zephyrproject/.venv/bin/activate
(.venv)> export ZEPHYR_BASE=~/zephyrproject/zephyr
(.venv)> west build -b nrf52840dk/nrf52840 . -p always
...
(.venv)> west flash -r jlink
-- west flash: rebuilding
ninja: no work to do.
-- west flash: using runner jlink
-- runners.jlink: reset after flashing requested
-- runners.jlink: JLink version: 8.26
-- runners.jlink: Flashing file: ~/swift-embedded-examples/nrfx-blink-sdk/build/zephyr/zephyr.hex
```

本示例需要 `-r jlink` 参数来使用 J-Link 工具，而不是使用 `nrfjprog`。`nrfjprog` 是该开发板的默认工具，并且已经[被弃用](https://www.nordicsemi.com/Products/Development-tools/nRF-Command-Line-Tools)。

## 自定义链接器

用 CMake 构建 Zephyr 项目时的默认链接器配置对简单项目来说效果很好，但也可以根据需要进行自定义。下面几节展示了为 Swift 自定义 Zephyr 项目链接的一些实用方法。

### 剥离未使用的段

将 Swift 编译到 Zephyr 项目时，你可能会看到链接器给出一些关于孤立段（例如 `.swift_modhash`）的警告：

```console
~/zephyr-sdk-0.17.0/arm-zephyr-eabi/bin/../lib/gcc/arm-zephyr-eabi/12.2.0/../../../../arm-zephyr-eabi/bin/ld.bfd: warning: orphan section `.swift_modhash' from `app/libapp.a(Main.swift.obj)' being placed in section `.swift_modhash'
[135/135] Linking C executable zephyr/zephyr.elf
~/zephyr-sdk-0.17.0/arm-zephyr-eabi/bin/../lib/gcc/arm-zephyr-eabi/12.2.0/../../../../arm-zephyr-eabi/bin/ld.bfd: warning: orphan section `.swift_modhash' from `app/libapp.a(Main.swift.obj)' being placed in section `.swift_modhash
```

可以向 Zephyr 传入一个丢弃这些段的自定义链接器脚本来消除这类警告，尤其是在这些段并不需要的时候。例如，可以在项目根目录创建一个名为 `sections.ld` 的脚本，内容如下：

```ld
/DISCARD/ : { *(.swift_modhash*) }
/DISCARD/ : { *(.ARM.attributes*) *(.ARM.exidx) }
```

然后，在 `CMakeLists.txt` 中添加下面这一行：

```cmake
# Remove unused sections
zephyr_linker_sources(SECTIONS "sections.ld")
```

由于未使用的段被剥离，这也有助于减小输出的 elf 或二进制文件的体积。不过，剥离哪些段时要小心，因为有些段可能是必需的。

### 链接 Swift 库

本示例将 Swift 中的 `swiftUnicodeDataTables` 库链接到 Zephyr 项目中。在使用字符串时，这对链接 Unicode 符号很有用。更多信息请参阅 <doc:Strings>。

要添加额外的链接器参数，可以针对 `zephyr_pre0` 和 `zephyr_final` 调用 CMake 的 `target_link_libraries`，如下所示：

```cmake
# The code is using a String as a Dictionary key and thus require linking with libswiftUnicodeDataTables.a
# We compute the path where this file reside, taking into accout how the toolchain is referenced (Swiftly or TOOLCHAINS env variable). 
find_program(SWIFTLY "swiftly")
IF(SWIFTLY)
  execute_process(COMMAND swiftly use --print-location OUTPUT_VARIABLE toolchain_path)
  cmake_path(SET additional_lib_path NORMALIZE "${toolchain_path}/usr/lib/swift/embedded/${CMAKE_Swift_COMPILER_TARGET}")
ELSE()
  get_filename_component(compiler_bin_dir ${CMAKE_Swift_COMPILER} DIRECTORY)
  cmake_path(SET additional_lib_path NORMALIZE "${compiler_bin_dir}/../lib/swift/embedded/${CMAKE_Swift_COMPILER_TARGET}")
ENDIF()

target_link_directories(zephyr_pre0 PRIVATE "${additional_lib_path}")
target_link_libraries(zephyr_pre0
    -Wl,--whole-archive
    swiftUnicodeDataTables
    -Wl,--no-whole-archive
    )

target_link_directories(zephyr_final PRIVATE "${additional_lib_path}")
target_link_libraries(zephyr_final
    -Wl,--whole-archive
    swiftUnicodeDataTables
    -Wl,--no-whole-archive
    )
```

根据 Swift 的安装方式，需要额外的代码来找到 `swiftUnicodeDataTables.a` 文件所在的正确路径。

构建时，根据目标架构的不同，随后可能会输出关于 32 位枚举的警告，如下所示：

```console
~/zephyr-sdk-0.17.0/arm-zephyr-eabi/bin/../lib/gcc/arm-zephyr-eabi/12.2.0/../../../../arm-zephyr-eabi/bin/ld.bfd: warning: ~/.local/share/swiftly/toolchains/6.1.0/usr/lib/swift/embedded/armv6m-none-none-eabi/libswiftUnicodeDataTables.a(UnicodeWord.cpp.o) uses 32-bit enums yet the output is to use variable-size enums; use of enum values across objects may fail
```

要消除这些警告，只需在 `target_link_libraries` 调用中添加 `-Wl,--no-enum-size-warning`。
