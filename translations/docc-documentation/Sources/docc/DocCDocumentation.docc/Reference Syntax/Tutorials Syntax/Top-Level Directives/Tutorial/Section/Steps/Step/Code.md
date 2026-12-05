# ``docc/Code``

定义教程页面上单个步骤的代码。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - name: 读者在执行该步骤时，在自己的项目中编辑的 Swift 代码文件的文件名和扩展名。该名称显示在该步骤的代码上方。（**必需**）
    - file: 代码在你的文档目录中所在的 Swift 文件的名称和扩展名。代码显示在教程页面上相关步骤的旁边。（**必需**）
    - previousFile: 上一个步骤的代码在你的文档目录中所在的 Swift 文件的名称和扩展名。DocC 使用该文件与当前步骤的代码进行比较，让读者能够看到哪些内容发生了变化。默认情况下，DocC 会自动将当前步骤的代码与上一个步骤的代码进行比较，找出差异。只有当你想覆盖默认的比较方式、改用另一个上一步文件时，才需要为这个参数提供值。（**可选**）
    - reset: 布尔值 `true` 或 `false`。将此参数设为 `true` 可以禁用与上一个步骤代码的比较。（**可选**）

## 概述

使用 `Code` 指令，在读者进行到教程页面上的某个步骤时显示代码清单。

![教程页面上交互式编码步骤的屏幕截图。步骤的文本显示在左侧，代码和结果预览显示在右侧。](4)

在你的 Swift 框架或包项目中，将代码清单写在一个 `.swift` 文件中。为了便于组织，好的做法是在代码库的教程文件夹中创建一个文件夹，用来存放所有的代码清单文件。同时建议你为代码清单文件制定一套命名约定，以便查找和引用。例如：

*[TutorialNameOrNumber]-[SectionNumber]-[StepNumber]-[DescriptiveName].swift*

在 `Code` 指令中，使用 `file` 参数列出代码清单文件的文件名和扩展名。构建教程时，DocC 会提取代码并将其显示在教程页面上。

使用 `name` 参数指明读者在执行该步骤时，在自己的项目中编辑的 Swift 文件的名称。该名称显示在代码上方。

添加一个 ``Image`` 指令，用来预览读者在执行该步骤后看到的内容。

```
@Tutorial(time: 30) {
    
    ...
    
    @Section(title: "Add a customization view") {
        
        ...
        
        @Steps {

            ...

            @Step {
                Add the `sloth` parameter to initialize the `CustomizedSlothView` in the preview provider, and pass a new `Sloth` instance for the value.
                
                @Code(name: "CustomizedSlothView.swift", file: "01-creating-code-02-07.swift") {
                    @Image(source: preview-01-creating-code-02-07, alt: "A portrait of a generic sloth displayed in the center of the canvas.")
                }
            }

            @Step {
                Set the preview provider sloth's `name` to `"Super Sloth"`, `color` to `.blue`, and `power` to `.ice`.
                
                @Code(name: "CustomizedSlothView.swift", file: "01-creating-code-02-08.swift") {
                    @Image(source: preview-01-creating-code-02-08, alt: "A portrait of an ice sloth on top, followed by four power icons below. The power icons, clockwise from top left, include: ice, fire, wind, and lightning. The ice icon is selected.")
                }    
            
                ...
            }
        }
    }
}
```

### 显示步骤之间的差异

DocC 会自动将每个步骤的代码与上一个步骤的代码进行比较，并在教程页面上突出显示差异，让读者知道需要在自己的代码中修改什么。小节的第一个步骤不会进行这种自动比较。对于任何步骤的代码，你都可以使用 `previousFile` 参数指定一个供 DocC 比较的文件，从而强制进行比较或覆盖默认比较。如果你不想显示任何差异，可以提供可选的 `reset` 参数并将其设为 `true`。

### 包含的元素

代码指令可以包含以下项目：

- term ``Image``: 一张图片，用来预览读者在执行该步骤后看到的内容。（**可选**）

### 容器元素

以下项目可以包含代码元素：

- ``Step``

## Topics

### 预览预期结果

- ``Image``

<!-- Copyright (c) 2021-2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->
