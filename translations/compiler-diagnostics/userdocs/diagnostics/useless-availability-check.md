# 无用的可用性检查（UselessAvailabilityCheck）

用于识别那些因为外层作用域已经限制了可用性而必定成功的 `if #available` 查询的警告。

## 概述

当 `if #available` 查询所检查的可用性已经被外层作用域的可用性所隐含时（例如包含它的声明的 `@available` 特性，或另一个 `if #available` 代码块），这个检查就是不必要的，该守卫在运行时总会成功。

```
@available(macOS 26.4, *)
struct WeatherView: View {
  var body: some View {
    if #available(macOS 26.0, *) { // warning: unnecessary check for 'macOS'; enclosing scope ensures guard will always be true
      // ...
    }
  }
}
```

上面的 `if #available` 检查可以移除，因为 `WeatherView` 已经被限制为 `macOS 26.4` 或更新版本，这就隐含了 `macOS 26.0` 或更新版本。
