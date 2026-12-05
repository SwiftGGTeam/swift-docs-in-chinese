# swift package build-cache configure

@Metadata {
    @PageImage(purpose: icon, source: command-icon)
}

配置构建缓存选项。

## 概述

```
package build-cache configure [--enable-caching]
  [--disable-caching] [--path=<path>]
  [--size-limit=<size-limit>] [--enable-diagnostic-remarks]
  [--disable-diagnostic-remarks]
  [--experimental-plugin-path=<experimental-plugin-path>]
  [--experimental-remote-service-path=<experimental-remote-service-path>]
  [--enable-prefix-mapping] [--disable-prefix-mapping]
  [--global] [--version] [--help]
```

- term **--enable-caching**:

*启用或禁用构建缓存。*


- term **--disable-caching**:

*启用或禁用构建缓存。*


- term **--path=\<path\>**:

*构建缓存的路径。*


- term **--size-limit=\<size-limit\>**:

*限制构建缓存的大小，可以是绝对大小（例如 '10G'），也可以是可用磁盘空间的百分比（例如 '50%'）。*


- term **--enable-diagnostic-remarks**:

*启用或禁用关于构建缓存命中和未命中的诊断备注。*


- term **--disable-diagnostic-remarks**:

*启用或禁用关于构建缓存命中和未命中的诊断备注。*


- term **--experimental-plugin-path=\<experimental-plugin-path\>**:

*兼容 LLVM 的构建缓存插件的路径。*


- term **--experimental-remote-service-path=\<experimental-remote-service-path\>**:

*远程构建缓存服务的路径。*


- term **--enable-prefix-mapping**:

*启用或禁用前缀映射，允许位于不同路径的同一个包的副本共享缓存的输出。*


- term **--disable-prefix-mapping**:

*启用或禁用前缀映射，允许位于不同路径的同一个包的副本共享缓存的输出。*


- term **--global**:

*应用于共享的全局配置，而不是本地包配置。*


- term **--version**:

*显示版本。*


- term **--help**:

*显示帮助信息。*
