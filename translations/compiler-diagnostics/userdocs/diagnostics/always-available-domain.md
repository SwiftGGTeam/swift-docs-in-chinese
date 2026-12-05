# 始终启用的可用性域（AlwaysAvailableDomain）

用于识别引用了已被永久启用的自定义可用性域的 `@available` 特性和 `if #available` 语句的警告。

## 概述

自定义可用性域（这是一项实验性特性，需要通过 `-enable-experimental-feature CustomAvailability` 开启）可以被声明为“永久启用”，这表示该域在编译时已知可用，并且在任何其他配置下都不会变为不可用。这种状态适合用来表示那些已被永久启用的特性所对应的特性开关。

如果把某个代码区域限制为仅在某个永久启用的可用性域中可用，编译器就会产生诊断，建议你移除这个限制。例如：

```
@available(MyFeature) // warning: '@available' has no effect because 'PermanentlyEnabled' is always available
struct MyFeatureView: View {
  // ...
}
```
