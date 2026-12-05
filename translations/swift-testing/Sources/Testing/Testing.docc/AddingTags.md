# 为测试添加标签

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2023 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

使用标签提供语义信息，以便组织、筛选测试并自定义其显示外观。

## 概述

一个复杂的包或项目可能包含成百上千个测试和套件。其中的某些测试可能具有某个共同点，例如是*关键的*或*不稳定的*。测试库包含一种称为*标签*的 trait，你可以添加它来对测试进行分组和归类。

标签与测试套件不同：测试套件在源代码层面为测试函数施加结构，而标签为测试提供语义信息，这些信息可以与任意数量的其他测试共享，跨越测试套件、源文件，甚至测试 target。

## 添加标签

要为测试添加标签，请使用 ``Trait/tags(_:)`` trait。该 trait 接受一个标签序列作为参数，这些标签随后会在运行时应用到相应的测试上。如果对某个测试套件应用了标签，那么该套件中的所有测试都会继承这些标签。

测试库不会为任何标签赋予语义含义，标签的有无也不会影响测试库运行测试的方式。

标签本身是 ``Tag`` 的实例，表示为声明为 ``Tag`` 静态成员的具名常量。要声明一个具名常量标签，请使用 ``Tag()`` 宏：

```swift
extension Tag {
  @Tag static var legallyRequired: Self
}

@Test("Vendor's license is valid", .tags(.legallyRequired))
func licenseValid() { ... }
```

如果在不同的文件、模块或其他上下文中声明了两个同名的标签（上例中的 `legallyRequired`），测试库会将它们视为等同的。

如果需要将某个标签与包或项目（或其依赖）中其他地方声明的类似标签区分开来，请使用反向 DNS 命名法，为你的标签创建一个唯一的 Swift 符号名称：

```swift
extension Tag {
  enum com_example_foodtruck {}
}

extension Tag.com_example_foodtruck {
  @Tag static var extraSpecial: Tag
}

@Test(
  "Extra Special Sauce recipe is secret",
  .tags(.com_example_foodtruck.extraSpecial)
)
func secretSauce() { ... }
```

### 可以声明标签的位置

标签必须始终声明为 ``Tag`` 的成员，位于该类型的扩展中，或位于嵌套在 ``Tag`` 中的类型中。用第二个名称重新声明一个标签不会产生任何效果，测试库也无法识别这个额外的名称。下面的示例是不受支持的：

```swift
extension Tag {
  @Tag static var legallyRequired: Self // ✅ OK: Declaring a new tag.

  static var requiredByLaw: Self { // ❌ ERROR: This tag name isn't
                                   // recognized at runtime.
    legallyRequired
  }
}
```

如果一个标签作为具名常量声明在 ``Tag`` 类型的扩展之外（例如在文件的顶层，或在另一个无关的类型声明中），它就无法应用到测试函数或测试套件上。下面的声明是不受支持的：

```swift
@Tag let needsKetchup: Self // ❌ ERROR: Tags must be declared in an extension
                            // to Tag.
struct Food {
  @Tag var needsMustard: Self // ❌ ERROR: Tags must be declared in an extension
                              // to Tag.
}
```

<!--
HIDDEN: tag colors are experimental SPI.

## 内置标签

测试库预定义了以下符号化标签，你可以在任何测试 target 中使用它们，并将其应用到任何测试上：

- ``Tag/red``
- ``Tag/orange``
- ``Tag/yellow``
- ``Tag/green``
- ``Tag/blue``
- ``Tag/purple``

测试库不会为这些标签赋予任何语义含义，这些标签的有无也不会影响测试库运行测试的方式。

## 自定义标签的外观

默认情况下，运行测试时标签不会出现在测试的输出中。你可以为包中定义的标签指定颜色，这样在运行测试时，标签就会显示在输出中。

要为标签添加颜色，请在你的主目录中创建一个名为 `".swift-testing"` 的目录，并在其中添加一个名为 `"tag-colors.json"` 的文件。该文件应包含一个 JSON 对象（一个字典），其键是表示标签的字符串，其值表示标签的颜色。

- Note: 在 Windows 上，请在主目录下的 `"AppData\Local"` 目录中创建 `".swift-testing"` 目录，而不是直接在主目录中创建。

标签颜色可以用以下几种格式表示：

- 字符串 `"red"`、`"orange"`、`"yellow"`、`"green"`、`"blue"` 或 `"purple"`，表示对应的 ``Tag`` 预定义实例，如 ``Tag/red``、``Tag/orange``、``Tag/yellow``、``Tag/green``、``Tag/blue`` 和 ``Tag/purple``。
- 形如 `"#RRGGBB"` 的字符串，包含该颜色在设备无关的 RGB 色彩空间中的十六进制表示。
- `null` 字面量值，表示没有颜色。

例如，要将 `.critical` 标签的颜色设置为橙色，将 `.legallyRequired` 标签的颜色设置为蓝绿色，可以将 `"tag-colors.json"` 的内容设置为：

```json
{
  ".critical": "orange",
  ".legallyRequired": "#66FFCC"
}
```
-->
