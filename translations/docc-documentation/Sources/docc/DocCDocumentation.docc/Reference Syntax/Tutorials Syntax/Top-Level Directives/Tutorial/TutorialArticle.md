# ``docc/Article``

显示一个教程文章页面，讲解与你的 Swift 框架或包相关的概念性主题。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - time: 一个整数值，表示完成该教程的预计用时，以分钟为单位。（**可选**）

## 概述

`Article` 指令定义单个教程文章页面的结构，这种页面讲解与你的 Swift 框架或包相关的概念性主题。

教程文章支持许多与 ``Tutorial`` 指令相同的指令，但不会通过交互式练习来讲授内容。

### 包含的元素

教程页面可以包含以下项目：

- term ``Intro``: 显示在页面顶部、引人入胜的介绍文本，以及一张图片或一段视频。（**可选**）
- term ``ContentAndMedia``: 包含文本以及一张图片或一段视频的分组。至少需要一个 `ContentAndMedia` 指令，并且它必须是小节中的第一个元素。（**可选**）
- term ``Stack``: 一组水平排列的文本和媒体分组。（**可选**）
- term ``Assessments``: 测试读者对文章所述内容掌握程度的评估。（**可选**）
- term ``Image``: 显示在页面上的图片。（**可选**）

## Topics

### 提供介绍

- ``Intro``

### 自定义页面布局

- ``ContentAndMedia``
- ``Stack``

### 显示图片

- ``Image``

### 测试读者的知识

- ``Assessments``

<!-- Copyright (c) 2023 Apple Inc and the Swift Project authors. All Rights Reserved. -->
