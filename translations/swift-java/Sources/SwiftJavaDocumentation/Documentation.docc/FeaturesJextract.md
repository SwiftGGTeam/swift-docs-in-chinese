# 功能：jextract

使用 jextract 从 Java 调用 Swift 的详细功能文档。

## 概述

下面各节逐一介绍 jextract 支持的每项功能，并将 Swift 定义与 JNI 和 FFM 两种模式下生成的 Java API 并列展示。

关于如何在 JNI 模式和 FFM 模式之间进行选择，请参阅 <doc:FeaturesOverview>。

### 构造器

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ClassesSwift.swift", slice: "initializers")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ClassesJavaJNI", slice: "classUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/ClassesJavaFFM", slice: "classUsageJava")
   }
}

类和结构体的构造器都可以被导入。

### 类成员

Swift 的 `class` 方法和计算属性会被导入为生成的 Java 包装类型上的 `static` 方法。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ClassesSwift.swift", slice: "classMembers")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ClassesJavaJNI", slice: "classMembersUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/ClassesJavaFFM", slice: "classMembersUsageJava")
   }
}

### 可失败构造器 / 可抛出构造器

JNI 模式支持可失败构造器和可抛出构造器。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ThrowingInitSwift.swift", slice: "throwingInitDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ThrowingInitJavaJNI", slice: "throwingInitUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 析构器

当外围的 arena（JNI 模式下为 `SwiftArena`，FFM 模式下为 `AllocatingSwiftArena`）关闭时，类和结构体会被自动清理。Java 一侧不需要显式的析构调用。

### 枚举

带有关联值的 Swift 枚举会被提取为一个对应的 Java `class`。每个成员都会变成一个静态工厂方法，关联值则通过返回 `Optional` record 的 `getAsX` 方法来访问。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/EnumsSwift.swift", slice: "enumDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/EnumsJavaJNI", slice: "enumUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

#### switch 与模式匹配

如果只需简单地进行 switch 而不访问关联值，请使用 `getDiscriminator()`：

@Snippet(path: "Snippets/EnumsJavaJNI", slice: "enumDiscriminatorUsageJava")

在 Java 21 及以上版本中，`getCase(arena)` 会返回一个 `Vehicle.Case` 值，它可以与 [switch 的模式匹配](https://openjdk.org/jeps/441)配合使用，让你直接绑定每个成员的关联值：

@Snippet(path: "Snippets/EnumsJavaJNI", slice: "enumSwitchUsageJava")

每个成员类型（例如 `Vehicle.CarCase`）都是一个 `record`，因此在 Java 21 及以上版本中，你还可以按位置对它进行解构（`case Vehicle.CarCase(var name, var trailer)`）；在 Java 16 及以上版本中，可以通过 [instanceof 的模式匹配](https://openjdk.org/jeps/394)获取相同的值。

### RawRepresentable 枚举

jextract 支持提取遵循 `RawRepresentable` 的枚举，从而可以使用可失败构造器和 `rawValue` 属性。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/RawRepresentableEnumsSwift.swift", slice: "rawRepresentableEnum")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/RawRepresentableEnumsJavaJNI", slice: "rawRepresentableEnumUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 全局函数

Swift 全局函数会被导入为生成的库类上的静态方法。

### 成员函数

类和结构体的成员函数会被导入为生成的 Java 包装类型上的实例方法。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/StructsSwift.swift", slice: "memberFunctions")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/StructsJavaJNI", slice: "structUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/StructsJavaFFM", slice: "structUsageJava")
   }
}

### 抛出函数

可抛出的 Swift 函数会被导入为抛出异常的 Java 方法。在 FFM 模式下，异常类型为 `SwiftJavaErrorException`。在 JNI 模式下，抛出的异常取决于 Swift 错误，具体如下所述。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ThrowingSwift.swift", slice: "throwingFunction")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ThrowingJavaJNI", slice: "throwUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/ThrowingJavaFFM", slice: "throwUsageJava")
   }
}

#### JNI 模式下的错误

在 JNI 模式下，被提取的、遵循 `Error` 或 `LocalizedError` 的 Swift 类型，会被生成为继承自 `org.swift.swiftkit.core.SwiftError` 的 Java 类，而 `SwiftError` 是一个 `java.lang.Exception`。`getMessage()` 会返回该错误的 Swift `String(describing:)` 结果。

当 Swift 函数抛出这样的错误时，Java 收到的正是这个类。类型未被提取的错误（例如非公开的错误类型）会作为 `org.swift.swiftkit.core.SwiftErrorException` 抛出，它同样是一个 `SwiftError`。

Swift 的类型化抛出（`throws(MyError)`）在 Java 中会变成受检的 `throws MyError`，而未指定类型的 `throws` 仍为 `throws Exception`。可抛出的异步函数会返回一个 `CompletableFuture`，它会因同一个异常而以异常方式完成，该异常可以作为 `get()` 抛出的 `ExecutionException` 的 cause 获取。

```java
try {
    MySwiftLibrary.throwTyped("");
} catch (MySwiftError e) {
    switch (e.getCase()) {
        case MySwiftError.SwiftErrorCase _ -> System.out.println("swift error");
        case MySwiftError.InvalidInputCase(var reason) -> System.out.println(reason);
    }
}
```

### 存储属性

存储的 `var` 和 `let` 属性会被导入为 getter/setter 方法。带有 `willSet` 和 `didSet` 观察器的属性也能透明地工作。

### private(set) 属性

在 JNI 模式下，声明为 `public private(set) var` 的属性在 Java 一侧导入时只有 getter；setter 会被省略，这样属性的写访问限制就能跨越语言边界得到保留。FFM 模式目前还不会应用这一限制。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ClassesSwift.swift", slice: "privateSetProperty")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ClassesJavaJNI", slice: "privateSetUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 计算属性

计算属性的导入方式与存储属性相同：导入为 getter（以及可选的 setter）方法。可抛出的计算属性在 JNI 模式下受支持，但在 FFM 模式下尚不支持。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ClassesSwift.swift", slice: "computedProperties")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ClassesJavaJNI", slice: "computedPropertiesUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 异步函数

异步函数会被导入为返回 Future 类型的 Java 函数。

提取异步函数有两种模式，可以通过 `swift-java.config` 中的 `asyncFuncMode` 设置，或者等效的 `--async-func-mode` 命令行选项进行配置：

- **`completableFuture`（默认）**：`async` 函数返回 `java.util.concurrent.CompletableFuture`
- **`legacyFuture`**：用于无法使用 `CompletableFuture` 的平台（例如 Android 23 及以下版本），`async` 函数返回 `java.util.concurrent.Future`

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/AsyncSwift.swift", slice: "asyncDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/AsyncJavaJNI", slice: "asyncUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

#### 异步函数与 Kotlin async/await

由于 Kotlin 为 Future 类型提供了 `suspending fun` 扩展方法，因此可以在 Kotlin 中对这类从 Swift 提取出来的 `async` 函数调用 `.await()`，如下所示：

```kotlin
import com.example.swift.MySwiftLibrary
import kotlinx.coroutines.future.await

suspend fun useAsyncSum() {
  // MySwiftLibrary.asyncSum returns a java.util.concurrent.CompletableFuture<Long>
  val result: Long = MySwiftLibrary.asyncSum(10, 12).await()
  println("result = $result")
}
```

这依赖于 Kotlin 的 `kotlinx-coroutines-jdk8` 库，它为 `java.util.concurrent.CompletableFuture` 添加了 `await()` 扩展函数。

### 集合

数组在跨越边界时会被复制。字典和集合则以包装着实时 Swift 值的包装类型交给 Java。

#### 数组

基本类型的数组（`[UInt8]`、`[Int32]`、`[Double]`、`[String]`）在 JNI 和 FFM 两种模式下都受支持，并映射到对应的 Java 数组类型（`byte[]`、`int[]`、`double[]`、`String[]`）。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ArraysSwift.swift", slice: "primitiveArrays")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ArraysJavaJNI", slice: "primitiveArraysUsage")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/ArraysJavaFFM", slice: "primitiveArraysUsage")
   }
}

由 jextract 导入的用户自定义类型的数组（`[MySwiftClass]`）以及嵌套数组（`[[UInt8]]`、`[[String]]`）在 JNI 模式下受支持。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ArraysSwift.swift", slice: "customTypeArrays")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ArraysJavaJNI", slice: "customTypeArraysUsage")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

#### InlineArray

固定大小的内联数组（Swift 的 `InlineArray<N, T>`，语法糖为 `[N of T]`）在解析 Swift 源代码时可以被识别，但在两种模式下都尚未被提取。使用它们的声明会被跳过。

#### 字典

Swift 字典（`[Key: Value]`）会使用 `SwiftDictionaryMap<Key, Value>` Java 包装类型导入。创建包装类型时不会复制字典；它通过在每次操作时向 Swift 值发起一次 JNI 下行调用（downcall）来实现 `java.util.Map`。使用 `SwiftDictionaryMap::toJavaMap` 可以将其复制到 Java 堆上的一个 `java.util.Map` 中。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/DictionariesSwift.swift", slice: "dictionaryDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/DictionariesJavaJNI", slice: "dictionaryUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

#### 集合（Set）

Swift 集合（`Set<Element>`）会使用 `SwiftSet<Element>` Java 包装类型导入。与字典一样，创建包装类型时不会复制，每次操作都是一次 JNI 下行调用。使用 `SwiftSet::toJavaSet` 可以将其复制到 Java 堆上的一个 `java.util.Set` 中。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/SetsSwift.swift", slice: "setDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/SetsJavaJNI", slice: "setUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 字节与缓冲区

传递原始字节有几种方式，区别在于字节是被复制，还是被原地访问。

#### 字节数组

在两种模式下，`[UInt8]` 都通过复制映射到 Java 的 `byte[]`。

注意，Java 的 `byte` 是有符号的，因此值为 `200` 的 Swift `UInt8` 在 Java 一侧读出来是 `-56`；请参阅 <doc:FeaturesJextract#基本类型与无符号类型>。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ArraysSwift.swift", slice: "primitiveArrays")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ArraysJavaJNI", slice: "primitiveArraysUsage")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/ArraysJavaFFM", slice: "primitiveArraysUsage")
   }
}

JNI 模式还支持嵌套的字节数组（`[[UInt8]]`）。

#### 原始字节缓冲区

接受 `UnsafeRawBufferPointer` 的 Swift 函数在两种模式下都可以调用，只是缓冲区在 Java 一侧的呈现方式不同。

在 JNI 模式下，它是一个普通的 `byte[]`。jextract 会在调用期间（通过 JNI 的 `GetByteArrayElements`）获取数组的元素，并将覆盖这些元素的缓冲区交给 Swift；这块内存是数组本身还是一份副本，由 JVM 决定。

在 FFM 模式下，它是一个 `MemorySegment`，Swift 会原地读取它，不进行任何复制。在两种模式下，缓冲区都只在调用期间有效，因此 Swift 一侧不得存储它。

`UnsafeMutableRawBufferPointer` 也以同样的方式受支持：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/RawBufferSwift.swift", slice: "rawBufferDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/RawBufferJavaJNI", slice: "rawBufferUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/RawBufferJavaFFM", slice: "rawBufferUsageJava")
   }
}

还可以编写接受来自 Swift 一侧的缓冲区的闭包，如下所示：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/RawBufferSwiftFFM.swift", slice: "rawBufferDefinition")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/RawBufferJavaFFM", slice: "withBufferUsageJava")
   }
}

#### Java ByteBuffer

在 FFM 模式下，生成的 `Data` 包装类型可以与 `java.nio.ByteBuffer` 相互转换。将字节传入：

@TabNavigator {
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/DataJavaFFM", slice: "byteBufferUsageJava")
   }
}

以及将字节取出：

@TabNavigator {
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/DataJavaFFM", slice: "byteBufferToUsageJava")
   }
}

在 JNI 模式下，复制出字节的方式是 `Data.toByteArray()`。关于 `Data` 类型本身，请参阅 <doc:FeaturesJextract#Data>。

#### Java MemorySegment（仅限 FFM）

`Data.toMemorySegment(arena)` 会将字节复制到在给定 arena 中分配的内存里，并将其作为 `java.lang.foreign.MemorySegment` 返回。这是一次复制，之后 JVM 会直接读取这块原生内存，而不会再复制一次到 Java 堆上。如果想完全不复制地读取字节，请使用 `withUnsafeBytes`（见下文）。

> Important: `MemorySegment` 是 Foreign Function & Memory API（[JEP 454](https://openjdk.org/jeps/454)）的一部分，自 JDK 22 起成为正式特性。它仅在 FFM 模式下可用；JNI 模式中没有与 `MemorySegment` 等价的东西。

@Snippet(path: "Snippets/DataJavaFFM", slice: "memorySegmentUsageJava")

### 泛型类型

对泛型类型的支持仍在开发中，且较为有限。包含类型参数（例如 `T`）的成员不会被导出。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/GenericsSwift.swift", slice: "genericTypeDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/GenericsJavaJNI", slice: "genericTypeUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 泛型类型特化

类型上的条件扩展或约束扩展（例如 `extension Box where Element == Fish`）无法安全地暴露在泛型 Java 包装类型上。为此，jextract 会检测 `typealias FishBox = Box<Fish>` 这样的类型别名并进行*特化*——暴露一个专门的 `FishBox` Java 类，并应用所有匹配的扩展。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/SpecializationSwift.swift", slice: "boxSpecialization")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/SpecializationJavaJNI", slice: "specializationUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

`FishBox` 除了拥有 `Box` 自身的成员外，还带有约束扩展中的 `describeFish()`；并且与泛型的 `Box` 不同，它没有 Java 类型参数。

#### 通过 swift-java.config 进行特化

当你能控制被包装的 Swift 源代码时，上面的 `typealias` 就能奏效。如果你无法控制（例如，你正在对一个无法编辑的依赖运行 jextract），可以在 `swift-java.config` 中使用 `specialize` 键请求同样的特化，而完全不需要改动 Swift 源代码：

```json
{
  "specialize": {
    "FishBox": {
      "base": "Box",
      "typeArgs": {"Element": "Fish"}
    }
  }
}
```

这会生成与 `typealias FishBox = Box<Fish>` 方式相同的 `FishBox` Java 类，并应用相同的约束扩展成员。完整的字段参考请参阅 <doc:SwiftJavaConfigFile#specialize>。

### 元组

元组会被导入为 `Tuple2`、`Tuple3` 等类型，带有按位置访问的 `$0`、`$1` 访问器。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/TuplesSwift.swift", slice: "tupleDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/TuplesJavaJNI", slice: "tupleUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/TuplesJavaFFM", slice: "tupleUsageJava")
   }
}

在 JNI 模式下，元组元素还可以是 `String` 或包装类型，并且带标签的元组除了按位置访问的访问器之外，还会获得具名访问器。FFM 模式目前仅支持由基本类型元素组成的元组。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/TuplesSwift.swift", slice: "stringTupleDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/TuplesJavaJNI", slice: "stringTupleUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 协议

Swift 的 `protocol` 类型会被导入为 Java 的 `interface`。包装了 Swift 实例的具体类型可以传给协议类型的参数。

> Note: 在 FFM 模式下，`any DataProtocol` 会被当作 `Foundation.Data` 处理；见下文。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ProtocolsSwift.swift", slice: "protocolDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ProtocolsJavaJNI", slice: "protocolUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

使用 `any`、`some` 或泛型的协议参数都会被导入为 Java 泛型：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ProtocolsSwift.swift", slice: "protocolUsage")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ProtocolsJavaJNI", slice: "takeProtocolUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 存在类型参数与不透明类型参数

在 JNI 模式下，存在类型参数（`any SomeProtocol`、`any (A & B)`）和不透明类型参数（`some Builder`）都会被导入为带有适当边界的 Java 泛型。FFM 模式尚不支持。

例如：
```swift
func f<S: A & B>(x: S, y: any C, z: some D)
```
会变成：
```java
<S extends A & B, T1 extends C, T2 extends D> void f(S x, T1 y, T2 z)
```
只能传入由 Swift 支撑的实例；这样就可以传入由 jextract 生成的、遵循给定 Swift 协议的具体类型。

### 返回协议类型

支持返回单个协议的存在类型值（`any SomeProtocol`）或不透明类型值（`some SomeProtocol`）的函数。返回的值会被包装在一个生成的*存在类型盒子*（existential box）中：这是一个名为 `<Protocol>Box`、实现了该协议对应 Java `interface` 的 Java 类。盒子同时携带具体值及其类型元数据，并通过专门的原生 thunk 派发每个协议要求，该 thunk 会根据这个值重新构造出存在类型。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ReturnProtocolSwift.swift", slice: "returnProtocolFunctions")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ReturnProtocolJavaJNI", slice: "returnProtocolUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

使用返回值的方式与使用其他任何导入的接口相同：可以通过盒子调用它的要求，可以把它传回接受该协议的函数（包括泛型参数和不透明类型参数），并且细化的协议既会暴露它自己的要求，也会暴露它继承的要求。

> Note: 目前不支持静态要求（`static func`、`init`），也不支持返回*组合*存在类型（`any (A & B)`）。

### Foundation 类型

少数 Foundation 值类型会按名称被识别，并桥接到相应的 Java 表示，而不是被当作不透明的 Swift 值处理。

#### Data

接受或返回 `Foundation.Data` 的 Swift 方法会使用 Java `Data` 包装类型进行提取。

在 **FFM 模式**下，生成的包装类型通过 `withUnsafeBytes` 提供零复制访问，还提供 `toByteArray`、`toByteBuffer` 和 `toMemorySegment(arena)`，用于复制到由 JVM 管理的内存中。

在 **JNI 模式**下，使用 `Data.toByteArray()` 将底层的原生数据复制到 Java 字节数组中。JNI 模式下无法使用真正零复制的 `withUnsafeBytes`。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/DataSwift.swift", slice: "dataDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/DataJavaJNI", slice: "dataUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/DataJavaFFM", slice: "dataUsageJava")
   }
}

在 FFM 模式下，还可以完全不把返回的字节复制到 JVM 中就读取它们：

@Snippet(path: "Snippets/DataJavaFFM", slice: "withUnsafeBytesUsageJava")

#### Date

在 JNI 模式下，`Foundation.Date` 会被导入为一个生成的 `Date` 包装类。它通过 `toInstant()` 和 `Date.fromInstant(instant, arena)` 与 `java.time.Instant` 相互转换，并暴露 `getTimeIntervalSince1970()`。FFM 模式尚不支持。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/FoundationTypesSwift.swift", slice: "dateDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/FoundationTypesJavaJNI", slice: "dateUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

#### UUID

在 JNI 模式下，`Foundation.UUID` 直接映射到 `java.util.UUID`，因此 UUID 可以在两个方向上传递而无需包装类型。FFM 模式尚不支持。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/FoundationTypesSwift.swift", slice: "uuidDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/FoundationTypesJavaJNI", slice: "uuidUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

#### URL

`Foundation.URL` 和 `FoundationEssentials.URL` 都能被识别并导入。在 Java 一侧，它们表现为一个由 Swift 值支撑的生成 `URL` 包装类，因此 URL 可以跨越边界传递，无需手动进行字符串转换。由于 Swift 的 `URL(string:)` 是可失败的，从 Java 构造 URL 时会返回一个 `Optional<URL>`。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/FoundationTypesSwift.swift", slice: "foundationURLDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/FoundationTypesJavaJNI", slice: "foundationURLUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 可选类型的参数和返回类型

可选的基本类型使用 Java 的 `OptionalLong`、`OptionalInt` 等。可选的对象使用 `java.util.Optional<T>`。可选类型的参数在两种模式下都能使用：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/OptionalsSwift.swift", slice: "optionalParameterDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/OptionalsJavaJNI", slice: "optionalParameterUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/OptionalsJavaFFM", slice: "optionalParameterUsageJava")
   }
}

可选类型的*返回*类型仅在 JNI 模式下受支持：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/OptionalsSwift.swift", slice: "optionalDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/OptionalsJavaJNI", slice: "optionalUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 基本类型与无符号类型

Java 不支持无符号数（16 位宽的 `char` 除外），因此 Swift 的无符号整数类型会被映射为位宽相同的对应类型。这存在潜在的危险——例如，存储在 `UInt8` 中的 `200` 在 Java 中会被解释为值为 `-56` 的 `byte`。

| Swift 类型 | Java 类型      |
|------------|----------------|
| `Int8`     | `byte`         |
| `UInt8`    | `byte`（有损） |
| `Int16`    | `short`        |
| `UInt16`   | `char`         |
| `Int32`    | `int`          |
| `UInt32`   | `int`（有损）  |
| `Int64`    | `long`         |
| `UInt64`   | `long`（有损） |
| `Float`    | `float`        |
| `Double`   | `double`       |

#### @Unsigned 注解

由于仅凭 Java 类型无法表达某个值在 Swift 中是无符号的，jextract 会用 `org.swift.swiftkit.core.annotations` 中的 `@Unsigned` 注解标记每个这样的值。该注解在运行时不强制执行任何约束；它只记录一个负的 Java 值应当被解读为一个很大的正值，并为静态分析工具提供检查依据。它在运行时会被保留，因此也可以通过反射看到。

该注解会直接放在参数上；当无符号的是*返回*类型时，则放在方法本身上：

```swift
// Swift
public func takeUnsignedLong(arg: UInt64)
public func returnUnsignedLong() -> UInt64
public func unsignedLong(first: UInt64, second: UInt32) -> UInt32
```

会生成：

```java
// Java (generated)
public static void takeUnsignedLong(@Unsigned long arg) { ... }

@Unsigned
public static long returnUnsignedLong() { ... }

@Unsigned
public static int unsignedLong(@Unsigned long first, @Unsigned int second) { ... }
```

由无符号元素组成的集合会作为一个整体被标注，而不是按元素逐一标注：

```swift
// Swift
public func acceptArray(array: [UInt8])
public func returnArray() -> [UInt8]
```

```java
// Java (generated)
public static void acceptArray(@Unsigned byte[] array) { ... }

@Unsigned
public static byte[] returnArray() { ... }
```

`Set` 和 `Dictionary` 也是如此：只要键*或*值是无符号的，就会出现该注解；并且它会递归地应用，因此 `[[UInt8]]` 也会被标注。

> Note: `UInt16` 同样会被标注，尽管 `char` 本身就是一个无符号的 16 位类型，转换也是无损的。在任何情况下，该注解都会如实记录 Swift 类型。

Swift 中字长大小的 `Int` 和 `UInt` 会被导入为 `long`，它足够容纳 64 位的 Swift `Int`。在 Swift 一侧可能是 32 位的情况下，生成的 Java 代码会对参数和返回值进行范围检查，对于无法容纳的值抛出 `SwiftIntegerOverflowException`。

### 字符串

字符串通过跨语言边界复制数据的方式传递。在两种模式下，无论作为参数还是返回类型，Swift `String` 都会变成 Java `String`。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/StringsSwift.swift", slice: "stringFunction")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/StringsJavaJNI", slice: "stringUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/StringsJavaFFM", slice: "stringUsageJava")
   }
}

### 下标

Swift 下标会被导入为 `getSubscript`/`setSubscript` 方法。带参数的下标会在生成的 Java 方法上保留这些参数。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/StructsSwift.swift", slice: "subscriptDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/SubscriptsJavaJNI", slice: "subscriptUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/StructsJavaFFM", slice: "subscriptUsageJava")
   }
}

### 运算符

Swift 运算符会被导入为以运算符组成部分命名的 Java 静态方法；例如，`+` 变为 `plus`，`++` 变为 `plusPlus`。有些方法有特殊的名称，例如 `==` 变为 `isEqual`。前缀运算符和后缀运算符同样受支持。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/OperatorsSwift.swift", slice: "operators")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/OperatorsJavaJNI", slice: "operatorsUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/OperatorsJavaFFM", slice: "operatorsUsageJava")
   }
}

#### 前缀运算符和后缀运算符

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/OperatorsSwift.swift", slice: "prefixPostfixOperators")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/OperatorsJavaJNI", slice: "prefixPostfixOperatorsUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/OperatorsJavaFFM", slice: "prefixPostfixOperatorsUsageJava")
   }
}

如果一个类型同时声明了同一运算符的前缀形式和后缀形式，例如 `prefix func ...` 和 `postfix func ...`，那么对应的 Java 方法会带上 `Prefix` 或 `Postfix` 后缀：`dotDotDotPrefix` 和 `dotDotDotPostfix`。

### 闭包

Swift 闭包参数会变成可以用 lambda 表达式实现的 Java 函数式接口。

在 JNI 模式下，jextract 生成的接口会声明 `apply`，以及一个调用它的默认 `invoke` 方法。Kotlin 会把名为 `invoke` 的方法视为 invoke 运算符，因此 Kotlin 代码可以用 `handler(x)` 的方式调用闭包值。对于 `java.util.function` 中已有接口可以覆盖的闭包（例如 `(Int64) -> Int64` 对应 `LongUnaryOperator`），则改用该接口。

#### 非逃逸闭包

返回 `Void` 或参数/结果为基本类型的非逃逸闭包在两种模式下都受支持。

> Note: 在 FFM 模式下，返回值的闭包（例如 `() -> Bool`）可以正常工作，但返回 `Void` 的上行调用（upcall）尚未实现。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/ClosuresSwift.swift", slice: "closureDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/ClosuresJavaJNI", slice: "closureUsageJava")
   }
   @Tab("Java (FFM)") {
      @Snippet(path: "Snippets/ClosuresJavaFFM", slice: "closureUsageJava")
   }
}

#### 逃逸闭包

支持返回 `Void` 或参数/结果为基本类型的 `@escaping` 闭包。闭包会被存储在 Swift 一侧，并且可以被多次触发。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/EscapingClosuresSwift.swift", slice: "escapingClosureDefinition")
   }
   @Tab("Java (JNI)") {
      @Snippet(path: "Snippets/EscapingClosuresJavaJNI", slice: "escapingClosureUsageJava")
   }
   @Tab("Java (FFM): not supported") {
      @Snippet(path: "Snippets/NotSupportedYetJavaFFM", slice: "notSupportedYet")
   }
}

### 类型扩展

Swift 类型扩展（例如 `extension String { ... }`）在两种模式下都受支持。扩展的方法会出现在生成的 Java 包装类型上。

### 嵌套类型

嵌套类型（例如 `struct Hello { struct World {} }`）在 JNI 模式下受支持。FFM 模式尚不支持。

### ARC 与生命周期安全

类实例使用 Swift 的自动引用计数（ARC）进行引用计数。Java arena（JNI 中为 `SwiftArena`，FFM 中为 `AllocatingSwiftArena`）负责管理生命周期——当 arena 关闭时，在其中分配的所有实例都会被释放。

### Sendable 与线程安全

遵循 `Sendable` 的 Swift 类型在 Java 一侧呈现时，生成的包装类上会带有 `@ThreadSafe` 注解，以告知 Java 调用方被包装的 Swift 值可以安全地跨线程共享。JNI 和 FFM 两种模式都会进行这种转换。

> Note: 目前尚不支持将 `@Sendable` 用作闭包参数的特性；闭包内部捕获的环境需要特殊处理。
