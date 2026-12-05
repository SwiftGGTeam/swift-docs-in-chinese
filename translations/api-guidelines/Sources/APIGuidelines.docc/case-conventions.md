# 遵循大小写约定

遵循大小写约定。

## 概述

类型和协议的名称使用 `UpperCamelCase`（大驼峰命名法）。其他所有名称使用 `lowerCamelCase`（小驼峰命名法）。

在美式英语中通常全部大写的[首字母缩写词和缩略词](https://en.wikipedia.org/wiki/Acronym)，应该根据大小写约定统一大写或统一小写：

```swift
var **utf8**Bytes: [**UTF8**.CodeUnit]
var isRepresentableAs**ASCII** = true
var user**SMTP**Server: Secure**SMTP**Server
```

其他首字母缩写词应该当作普通单词处理：

```swift
var **radar**Detector: **Radar**Scanner
var enjoys**Scuba**Diving = true
```
