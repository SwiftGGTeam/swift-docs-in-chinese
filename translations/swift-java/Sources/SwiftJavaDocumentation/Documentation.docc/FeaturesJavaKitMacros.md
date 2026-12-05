# 功能：JavaKit 宏

使用 JavaKit 宏（`@JavaClass`、`@JavaMethod`、`@JavaField`、`@JavaImplementation` 等）从 Swift 调用 Java 的详细功能文档。

## 概述

JavaKit 宏让你可以手写与 Java 类、方法和字段相对应的 Swift 声明；JNI 调用则由宏来生成。

当你想精确控制在 Swift 一侧暴露哪些内容，或者要用 Swift 实现 Java `native` 方法时，就可以使用它们。如果要包装整个 classpath 或 JAR，请改用 <doc:SwiftJavaWrapJava> 中介绍的源代码生成器。

要了解哪种互操作工具适合你的任务，请参阅 <doc:FeaturesOverview>。

> tip: WWDC2025 讲座「Explore Swift and Java interoperability」在大约[第 7 分钟处](https://youtu.be/QSHO-GUGidA?si=vUXxphTeO-CHVZ3L&t=448)介绍了 Java -> Swift 方向，在大约[第 10 分钟处](https://youtu.be/QSHO-GUGidA?si=QyYP5-p2FL_BH7aD&t=616)介绍了 Swift -> Java 方向。

### 包装 Java 类：@JavaClass

声明一个用 `@JavaClass("fully.qualified.JavaName")` 标注、继承自 `JavaObject` 的 Swift 类。字段变为 `@JavaField` 属性，方法变为 `@JavaMethod` 声明。宏会编写 JNI 绑定代码，使这个 Swift 声明成为一个由底层 Java 实例支撑的一等 Swift 类型。

```swift
@JavaClass("com.example.swift.HelloSwift")
open class HelloSwift: JavaObject {
  @JavaField public var value: Double
  @JavaField public var name: String

  @JavaMethod
  @_nonoverride public convenience init(environment: JNIEnvironment? = nil)

  @JavaMethod public func greet(_ name: String)
  @JavaMethod public func sayHelloBack(_ i: Int32) -> Double
}
```

声明之后，这个包装类型的用法与其他任何 Swift 类相同。下面的标签页展示了示例中的用法，以及它所包装的底层 Java 类。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitClassSwift.swift", slice: "classDefinition")
   }
   @Tab("Java") {
      @Snippet(path: "Snippets/JavaKitClassJava", slice: "helloClass")
   }
}

### Java 实例方法：@JavaMethod

在用 `@JavaClass` 标注的类型上，用 `@JavaMethod` 声明一个 Swift 方法。Swift 签名决定了 JNI 派发方式：参数和返回类型会在 Swift 与 Java 之间进行映射，会抛出异常的方法以 `throws` 的形式呈现，调用这个 Swift 方法就会调用底层的 Java 方法。

默认情况下，Swift 中的方法名与 Java 方法名完全一致。使用 `@JavaMethod("javaName")` 可以绑定到名称不同的 Java 方法。

### Java 静态方法：@JavaStaticMethod

静态方法位于该类的 `JavaClass<T>` 元类型的 `extension` 中，从而将实例派发与静态派发分开。

```swift
extension JavaClass<MyClass> {
  @JavaStaticMethod
  public func valueOf(_ i: Int32) -> MyClass?
}
```

随后，静态调用会通过元类型进行：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitReflectionSwift.swift", slice: "probablyPrime")
   }
}

### Java 字段：@JavaField 和 @JavaStaticField

Java 字段会变成类上（实例字段）或 `JavaClass<T>` 元类型上（静态字段）的 Swift `var` 属性。读写操作和方法一样，都通过 JNI 派发。

```swift
extension JavaClass<HelloSwift> {
  @JavaStaticField public var initialValue: Double
}
```

读取静态字段的写法如下：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitClassSwift.swift", slice: "staticFieldAccess")
   }
   @Tab("Java") {
      @Snippet(path: "Snippets/JavaKitClassJava", slice: "helloClass")
   }
}

### @JavaImplementation：用 Swift 实现 Java 原生方法

Java 类可以声明 `native` 方法，其实现由另一种语言提供。在 Swift 扩展上使用 `@JavaImplementation("fully.qualified.JavaName")` 即可提供这些实现。宏会生成 JVM 所需的 JNI 导出符号。

下面的示例是 `HelloSwift.java` 中声明的 `native String throwMessageFromSwift(String) throws` 方法在 Swift 一侧的实现。从实现中抛出的 Swift 错误，在调用方看来会表现为一个 Java 异常：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitImplementationSwift.swift", slice: "implementation")
   }
   @Tab("Java") {
      @Snippet(path: "Snippets/JavaKitImplementationJava", slice: "helloClass")
   }
}

同一个扩展还实现了 `native int sayHello(int, int)`；Java 类上声明的每个 `native` 方法都需要在这里有一个对应的 Swift 方法。

### Java 构造函数

Java 构造函数会以 Swift 构造器的形式暴露出来，这些构造器接受一个 `environment: JNIEnvironment? = nil` 参数。省略该参数时，会使用当前线程的 JNI 环境。宏会处理 JNI 类查找以及 `NewObject` 调用。

### 抛出异常的方法

声明为 `@JavaMethod ... throws` 的 Swift 方法，对应签名中包含 `throws` 的 Java 方法。

当 Java 一侧抛出异常时，生成的桥接代码会清除挂起的 JNI 异常，并将其作为遵循 `Error` 的 Swift `Throwable` 重新抛出。以 `Throwable` 捕获它，就可以访问底层的 Java 对象（`getMessage()`、`printStackTrace(_:)`、`.as(IOException.self)` 等）；如果你只需要描述信息，也可以将其作为普通的 `error` 捕获。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitThrowsSwift.swift", slice: "throwingMethods")
   }
}

> Important: 如果对应的 Java 方法可能抛出异常，而你在 Swift 声明中省略了 `throws`，那么 Java 异常会变成一个附带 Java 栈跟踪信息的 `fatalError`，因为它无处可传播。只要 Java 签名可能抛出异常，就请声明 `throws`。

在另一个方向上，从 `@JavaImplementation` 方法中抛出的 Swift 错误会被转换为 Java 异常：如果该错误本身是一个被包装的 Java `Throwable`，就会原样重新抛出；否则，会抛出一个携带该错误描述信息的 `java.lang.Exception`。

### 类型转换：.as(T.self)

`JavaObject` 提供了用于运行时检查的向下转型的 `as(_:)`，以及用于运行时类型检查的 `is(_:)`。两者都会查询底层的 Java 类层级结构，因此在整个 `@JavaClass(..., extends:)` 继承链上都能正确工作。

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitCastSwift.swift", slice: "castPattern")
   }
}

### 类型检查：.is(T.self)

`is(_:)` 执行运行时类型检查，而不会生成新的引用。它会查询 Java 类层级结构，因此基类实例不会将自己报告为子类的实例：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitCastSwift.swift", slice: "isCheck")
   }
}

### 数组

无论是参数还是返回值，Swift `[T]` 都映射到 Java `T[]`，这既适用于基本类型（`Int8`/`byte`、`Int32`/`int`、`Int64`/`long`、`Double`/`double` 等），也适用于 `String` 之类的对象类型。

在 Swift 包装类型上声明了数组方法之后，调用它的方式与调用任何接受或返回 `[T]` 的 Swift 函数完全相同：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitArraysSwift.swift", slice: "arraysUsage")
   }
   @Tab("Java") {
      @Snippet(path: "Snippets/JavaKitArraysJava", slice: "arrays")
   }
}

### 可选类型与可空性

Java 的 `Optional<T>`、`OptionalInt`、`OptionalLong` 和 `OptionalDouble` 会和其他任何 Java 类一样，被包装为 JavaKit 对象类型（`JavaOptional<T>`、`JavaOptionalInt` 等）。除此之外，`wrap-java` 还会生成第二个带有 `Optional` 后缀的访问器，它改用 Swift 原生的可选类型，因此 Java 的 `Optional<String> getText()` 会同时生成 `getText() -> JavaOptional<JavaString>!` 和 `getTextOptional() -> JavaString?`。字段也是如此：一个 `Optional<String> text` 字段会生成 `text` 和 `textOptional`。

请优先使用带 `Optional` 后缀的访问器；下面的示例使用的就是它们：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitOptionalsSwift.swift", slice: "optionalsWrapper")
   }
   @Tab("Java") {
      @Snippet(path: "Snippets/JavaKitOptionalsJava", slice: "threadSafeHelper")
   }
}

注意，这与 Java 隐式的引用可空性是两回事，后者在下面的「基本类型映射」中介绍：每个被包装的 Java 对象类型都会作为可选类型投影到 Swift 中。

### 基本类型映射

| Swift    | Java      |
|----------|-----------|
| `Bool`   | `boolean` |
| `Int8`   | `byte`    |
| `Int16`  | `short`   |
| `Int32`  | `int`     |
| `Int64`  | `long`    |
| `Float`  | `float`   |
| `Double` | `double`  |

Swift `String` 桥接到 `java.lang.String`。在底层 JNI 类型很重要的场合（例如存储一个可空的字符串字段），请显式使用包装类型 `JavaString`。

### JavaClass<T> 元类型与反射

`JavaClass<T>` 是 Java `Class` 对象在 Swift 中的表示。构造它时会执行 JNI 类查找。静态成员通过它来访问，而 `@JavaStaticMethod` 和 `@JavaStaticField` 声明应当添加在 `JavaClass<T>` 的自定义扩展中。

### Java 枚举常量

JavaKit 目前还不会将 Java 枚举导入为 Swift 枚举。在此之前，可以通过 `JavaClass<T>` 和 `@JavaStaticField` 访问这些常量——这与访问任何静态字段的模式相同。

```swift
extension JavaClass<RoundingMode> {
  @JavaStaticField public var HALF_UP: RoundingMode!
}
```

从 Swift 访问常量的写法如下：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitEnumSwift.swift", slice: "sieveUsage")
   }
}

### Java 类型继承

`@JavaClass("java.name", extends: Parent.self)` 会记录 Java 父类。Swift 类型也应当继承自该父类，这样 Swift 的类层级结构就与 Java 的保持一致。使用 `.as(T.self)` 进行的向下转型会遵从这一层级结构。

```swift
@JavaClass("com.example.swift.HelloSubclass", extends: HelloSwift.self)
open class HelloSubclass: HelloSwift {
  @JavaMethod
  @_nonoverride public convenience init(_ greeting: String, environment: JNIEnvironment? = nil)

  @JavaMethod public func greetMe()
}
```

从 Swift 构造子类的方式与 Java 中的构造函数调用相对应：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitInheritanceSwift.swift", slice: "inheritance")
   }
   @Tab("Java") {
      @Snippet(path: "Snippets/JavaKitInheritanceJava", slice: "helloSubclass")
   }
}

### 泛型类型参数

`java.util.ArrayList<E>` 之类的 Java 泛型类型会被包装为 Swift 泛型类。

由于 Java 的类型擦除，在方法签名中使用的泛型参数需要在 `@JavaMethod` 上提供一个 `typeErasedResult:` 提示，以便宏生成正确的 JNI 签名。这个提示按原样写出 Swift 返回类型，而宏在实际的 JNI 调用中使用擦除后的类型（`java.lang.Object`）：

```swift
@JavaClass("java.util.Stack")
open class Stack<Stack_E: AnyJavaObject>: JavaObject {
  public typealias E = Stack_E

  // public synchronized E java.util.Stack.pop()
  @JavaMethod(typeErasedResult: "E!")
  open func pop() -> E!
}
```

注意这里的 `Stack_E` 参数名以及 `E` 类型别名：`wrap-java` 会给类型参数加上类名前缀以避免冲突，然后通过类型别名恢复 Java 中的写法。完整的生成类型请参阅 `Sources/JavaStdlib/JavaUtil/generated/Stack.swift`。

### 方法重载

参数类型不同的 Swift 方法可以绑定到同名的不同 Java 重载——由宏生成的 JNI 签名来区分要调用哪个重载。实际的示例（多个 `add(...)` 重载）请参阅 `Sources/JavaStdlib/JavaUtil/generated/ArrayList.swift`。

### 线程安全与 Sendable

`wrap-java` 能识别 Java 类上的线程安全注解，并生成相应的 Swift 遵循。匹配是按简单名称进行的，因此注解可以来自 `javax.annotation.concurrent`、`net.jcip.annotations` 或你自己的项目：

| Java 注解  | 生成的 Swift 代码                                        |
|------------------|--------------------------------------------------------|
| `@ThreadSafe`    | `extension X: @unchecked Swift.Sendable { }`            |
| `@Immutable`     | `extension X: @unchecked Swift.Sendable { }`            |
| `@NotThreadSafe` | `@available(unavailable, *) extension X: Swift.Sendable { }` |

因此，带有注解的 Java 类无需你做任何额外工作，就可以跨越 Swift 并发的隔离边界：

@TabNavigator {
   @Tab("Swift") {
      @Snippet(path: "Snippets/JavaKitSendableSwift.swift", slice: "sendableConformance")
   }
   @Tab("Java (class)") {
      @Snippet(path: "Snippets/JavaKitSendableHelperJava", slice: "threadSafeHelper")
   }
   @Tab("Java (annotation)") {
      @Snippet(path: "Snippets/JavaKitSendableAnnotationJava", slice: "threadSafe")
   }
}

当你手写包装类型时，或者 Java 类没有带此类注解但你知道它是线程安全的时，请自行声明遵循：

```swift
@JavaClass("com.example.swift.ThreadSafeHelperClass")
open class ThreadSafeHelperClass: JavaObject, @unchecked Sendable {
  @JavaMethod
  @_nonoverride public convenience init(environment: JNIEnvironment? = nil)
}
```