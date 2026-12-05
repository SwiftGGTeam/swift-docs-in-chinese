# 在嵌入式 Swift 中使用库和模块

了解嵌入式 Swift 的库配置和链接模型。

## 概述

Swift 传统的库构建和使用模型是：库代码被编译为一个包含接口的 .swiftmodule，以及一个包含二进制代码的已编译库，即 .a 静态库或 .dylib/.so 动态库。客户端在构建时，编译期使用 .swiftmodule，链接时使用静态库或动态库。

嵌入式 Swift 中的库模型略有不同：库的所有 Swift 源代码都会被提升为可内联且对客户端构建可见（这对泛型代码是必需的，对非泛型代码则有利于优化），并最终序列化到 .swiftmodule（即库的接口）中。因此，库的编译后代码永远不会被用到，甚至根本不需要生成。例如：

```bash
# Build the library, only as a .swiftmodule. Notice that we never build the .o or .a for the library.
$ swiftc -target <target> -enable-experimental-feature Embedded -wmo \
  a.swift b.swift -module-name MyLibrary -emit-module -emit-module-path ./MyLibrary.swiftmodule

# Build the client, "-I ." add the current directory to the module search path list
$ swiftc -target <target> -enable-experimental-feature Embedded -wmo \
  client.swift -I . -c -o client.o
```

嵌入式 Swift 标准库也以同样的方式随工具链分发：它严格来说只是一个 .swiftmodule，任何地方都不存在已编译的代码。所有编译成机器码的工作都在客户端构建过程中完成。这样做的一大好处是，客户端构建可以提供额外的、决定 ABI 和 ISA 的标志，例如前面提到的 `-mfloat-abi`、`-fshort-enums`、`-mcpu`、`-march` 标志，并且客户端构建中的这些标志也会应用到所有库代码（包括标准库代码）上。
