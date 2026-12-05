# 使用字符串

在嵌入式 Swift 中启用完全符合 Unicode 规范的字符串支持。

## 概述

StaticString 和 String 类型在嵌入式 Swift 中都可以使用。与桌面版 Swift 一样，为了严格符合 Unicode 规范，字符串的某些操作需要用到 Unicode 数据表。在嵌入式 Swift 中，这些数据表以一个单独的静态库（libswiftUnicodeDataTables.a）提供，如果用户需要使用这些字符串操作，就必须手动将其链接进来。如果需要该库而没有链接，链接会因为缺少以下一个或多个符号而失败：

```
_swift_stdlib_getAge
_swift_stdlib_getBinaryProperties
_swift_stdlib_getCaseMapping
_swift_stdlib_getComposition
_swift_stdlib_getDecompositionEntry
_swift_stdlib_getGeneralCategory
_swift_stdlib_getGraphemeBreakProperty
_swift_stdlib_getMapping
_swift_stdlib_getMphIdx
_swift_stdlib_getNameAlias
_swift_stdlib_getNormData
_swift_stdlib_getNumericType
_swift_stdlib_getNumericValue
_swift_stdlib_getScalarBitArrayIdx
_swift_stdlib_getScalarName
_swift_stdlib_getScript
_swift_stdlib_getScriptExtensions
_swift_stdlib_getSpecialMapping
_swift_stdlib_getWordBreakProperty
_swift_stdlib_isLinkingConsonant
_swift_stdlib_nfd_decompositions
```

要解决这个问题，请链接 Swift 工具链资源目录（`lib/swift/`）中、你所使用的目标三元组之下的 `libswiftUnicodeDataTables.a`：

```bash
$ swiftc <inputs> -target armv6m-none-none-eabi -enable-experimental-feature Embedded -wmo -c -o output.o
$ ld ... -o binary output.o $(dirname `which swiftc`)/../lib/swift/embedded/armv6m-none-none-eabi/libswiftUnicodeDataTables.a
```

或者，在 CMake 构建中，可以尝试类似下面的做法，它会检查基于 Swiftly 的安装。

将 `COMPILER_TARGET` 变量更新为所需的架构。

```CMake
set(COMPILER_TARGET "riscv32-none-none-eabi")

find_program(SWIFTLY "swiftly")
IF(SWIFTLY)
  execute_process(COMMAND swiftly use --print-location OUTPUT_VARIABLE toolchain_path OUTPUT_STRIP_TRAILING_WHITESPACE)
  cmake_path(SET additional_lib_path NORMALIZE "${toolchain_path}/usr/lib/swift/embedded/${COMPILER_TARGET}")
ELSE()
  get_filename_component(compiler_bin_dir ${CMAKE_Swift_COMPILER} DIRECTORY)
  cmake_path(SET additional_lib_path NORMALIZE "${compiler_bin_dir}/../lib/swift/embedded/${COMPILER_TARGET}")
ENDIF()

target_link_directories(${COMPONENT_LIB} PUBLIC "${additional_lib_path}")
target_link_libraries(${COMPONENT_LIB}
    -Wl,--whole-archive
    swiftUnicodeDataTables
    -Wl,--no-whole-archive
    )

## decomment the below line to troubleshoot path issues if needed.
# message(" ----------::: ${additional_lib_path} :::---------- ")
```

**以下情况需要 Unicode 数据表（未完全列出）：**

- 比较 String 对象是否相等
- 对 String 进行排序
- 使用 String 的哈希值，尤其是将 String 用作字典的键
- 使用 String 的 `.count` 属性
- 使用感知 Unicode 的字符串处理 API（`.split()`、遍历字符、索引）
- 使用感知 Unicode 的 String 转换 API（`.uppercased()`、`.lowercased()` 等）

**作为对比，以下情况*不需要* Unicode 数据表（未完全列出）：**

- 使用 StaticString
- 创建、拼接、插值以及打印 String 对象
- 使用字符串的 `.utf8`、`.utf16` 和 `.unicodeScalars` 视图，包括使用它们的 .count 属性，以及将它们用作字典的键

需要手动链接 `libswiftUnicodeDataTables.a` 有几方面的原因，其中之一是让你明确表示确实需要这些数据表：由于它们的体积不容忽视，了解自己正在使用它们是很有用的。
