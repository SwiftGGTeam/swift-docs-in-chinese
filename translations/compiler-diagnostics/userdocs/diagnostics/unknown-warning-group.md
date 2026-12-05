# 未知的警告组（UnknownWarningGroup）

针对 `-Wwarning` 或 `-Werror` 中指定的无法识别的警告组发出的警告。


## 概述

```sh
swiftc -Werror non_existing_group file.swift
<unknown>:0: warning: unknown warning group: 'non_existing_group'
```

此类警告是在处理完所有指定警告组的行为之后才发出的，这意味着它们的行为同样可以被指定。例如：

```sh
swiftc -Werror UnknownWarningGroup -Werror non_existing_group file.swift
<unknown>:0: error: unknown warning group: 'non_existing_group'
```
