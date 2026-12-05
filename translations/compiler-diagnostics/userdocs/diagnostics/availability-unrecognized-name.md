# 无法识别的可用性平台（AvailabilityUnrecognizedName）

用于识别 `@available` 特性和 `if #available` 语句中无法识别的平台名称的警告。

## 概述

`AvailabilityUnrecognizedName` 组涵盖了当可用性相关结构中指定的平台名称无法被编译器识别时所发出的警告：

```
@available(NotAValidPlatform, introduced: 1.0) // warning: unrecognized platform name 'NotAValidPlatform'
public func function() {
  if #available(NotAValidPlatform 2.0, *) { // warning: unrecognized platform name 'NotAValidPlatform'
    // ...
  }
}
```

编译器会忽略 `@available` 特性和 `#available` 查询中带有无法识别的平台名称的可用性说明。
