# 被模块选择器淘汰的选项（OptionObsoletedByModuleSelectors）

表示某个编译器选项已被模块选择器特性（[SE-0491](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0491-module-selectors.md)）淘汰的警告。

## 概述

模块选择器特性取代了某些与控制所生成的 `.swiftinterface` 文件内容相关的编译器选项。当向编译器传入这些已淘汰的选项之一时，该选项会被忽略，并发出一条警告：

```
warning: ignoring '<option>'; this option has been obsoleted by module selectors (add '-disable-module-selectors-in-module-interface' to restore original behavior) [#OptionObsoletedByModuleSelectors]
```

要消除这条警告，请从你的构建设置中移除这个已淘汰的选项。如果你需要该选项原本提供的行为，请改为传入 `-disable-module-selectors-in-module-interface`。
