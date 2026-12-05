# 构造器和工厂方法的第一个实参

构造器和工厂方法调用的第一个实参，不应与基本名称构成一个短语。

## 概述

例如：`x.makeWidget(cogCount: 47)`。

关于工厂方法的更多信息，请参阅[工厂方法模式](https://en.wikipedia.org/wiki/Factory_method_pattern)。

✅ 例如，下面这些调用的第一个实参，读起来并不与基本名称属于同一个短语：

```swift
let foreground = **Color**(red: 32, green: 64, blue: 128)
let newPart = **factory.makeWidget**(gears: 42, spindles: 14)
let ref = **Link**(target: destination)
```

⛔ 在下面的例子中，API 作者试图让第一个实参与基本名称在语法上连贯起来。

```swift
let foreground = **Color(havingRGBValuesRed: 32, green: 64, andBlue: 128)**
let newPart = **factory.makeWidget(havingGearCount: 42, andSpindleCount: 14)**
let ref = **Link(to: destination)**
```

在实践中，这条指南与实参标签的相关指南（参阅 <doc:indistinguishable-arguments>）结合起来意味着：除非调用执行的是[值保留的类型转换](<doc:value-preserving-conversions>)，否则第一个实参都会有标签。

```swift
let rgbForeground = RGBColor(cmykForeground)
```
