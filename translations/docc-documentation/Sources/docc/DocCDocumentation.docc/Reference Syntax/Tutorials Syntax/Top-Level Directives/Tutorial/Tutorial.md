# ``docc/Tutorial``

显示一个教程页面，通过交互式编码练习讲解你的 Swift 框架或包的 API。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - time: 一个整数值，表示完成该教程的预计用时，以分钟为单位。（**可选**）
    - projectFiles: 代码库中一个归档文件的名称和扩展名，读者可以在按照教程步骤操作时下载并使用或参考它。（**可选**）

## 概述

`Tutorial` 指令定义单个教程页面的结构，这种页面通过一系列交互式步骤讲解你的 Swift 框架或包的 API。你的教程可以包含一个或多个这样的教程页面，读者从由 ``Tutorials`` 指令定义的目录页面导航到这些页面。

![教程页面顶部区域的屏幕截图。](tutorial-page)

### 创建教程文件

使用文本编辑器向你的文档目录添加一个教程文件，并确保文件名以 `.tutorial` 结尾。将下面的模板复制并粘贴到编辑器中。

```
@Tutorial(time: <#number#>) {
    @Intro(title: "<#text#>") {
        <#text#>
        
        @Image(source: <#file#>, alt: "<#accessible description#>")
    }
    
    @Section(title: "<#text#>") {
        @ContentAndMedia {
            <#text#>
            
            @Image(source: <#file#>, alt: "<#accessible description#>")
        }
        
        @Steps {
            @Step {
                <#text#>
                @Image(source: <#file#>, alt: "<#accessible description#>")
            }
            
            @Step {
                <#text#>
                @Code(name: "<#display name#>", file: <#filename.swift#>)
            }
        }
    }
}
```

### 估算完成时间

你可以在 `time` 参数中提供一个可选的估算值，让读者大致了解完成该教程页面可能需要多长时间。完成时间估算可以帮助读者了解学习你的 API 需要预留多少时间。

```
@Tutorial(time: 30) {

    ...

}
````

当你在各个教程页面上提供估算时间后，目录页面上的介绍部分会自动计算并显示整个教程的总完成时间估算。

### 提供源材料

如果你需要为教程添加可下载的材料，比如示例项目和代码示例，请将它们归档并添加到你的文档目录中。可以考虑提供一个基础项目，让读者在完成各个步骤时向其中添加代码，同时提供一个完成后的项目，供读者与自己的成果进行对比。

项目文件可以放在文档目录中的任何位置，但好的做法是将它们集中放在一个 Resources 文件夹中。如果你在文档目录中创建了教程文件夹，可能需要为教程单独创建一个这样的文件夹。

要与读者共享项目文件，请在 `projectFiles` 参数中提供归档文件的名称和扩展名。

```
@Tutorial(time: 30, projectFiles: "SlothCreatorFiles.zip") {

    ...

}
````

### 添加介绍

教程页面以一个介绍部分开头，由 ``Intro`` 指令定义。介绍是读者在页面上看到的第一样内容，因此它需要吸引读者阅读后面的内容，并让他们知道可以期待什么。介绍包含文本和一张用作该部分背景的图片，或者一个介绍视频的链接。

```
@Tutorial(time: 30) {
    @Intro(title: "Creating and Building a Swift Package") {
        This tutorial guides you through creating and building a Swift Package. Use the package to add your own re-usable classes and structures.
        
        @Image(source: creating-intro, alt: "An image of the Swift logo.")
    }

    ...
    
}
````

### 添加由步骤组成的小节

教程页面包含若干组供读者执行的步骤，这些步骤按逻辑组织成小节。例如，一个教程可以包含一个引导读者设置 Swift 包的步骤小节，以及另一个讲解如何向该包添加类的小节。

使用 ``Section`` 指令定义小节。你可以选择使用 ``ContentAndMedia`` 指令，以描述性文本和一张图片或一段视频动画作为开头。定义小节后，就可以使用 ``Steps`` 指令加入执行编码任务的步骤。要了解如何为步骤提供代码，请参阅 ``Code`` 指令。

```
@Tutorial(time: 30) {
    @Intro(title: "Creating Custom Sloths") {
        
        ...

    }
    
    @Section(title: "Create a Swift Package in a new directory") {
        @ContentAndMedia {
            
            ...
            
        }
        
        @Steps {
            @Step {
                Create the directory.
                
                @Image(source: placeholder-image, alt: "A screenshot showing the command to type in the terminal to create the directory.")
            }
            
            @Step {
                Create the Swift Package. 
                
                @Image(source: placeholder-image, alt: "A screenshot showing the command to type in the terminal to create the Swift package.")
            }
            
            @Step {
                
                ...

            }
            
            @Step {

                ...

            }
        }
    }
    
    @Section(title: "Add a customization view") {
        @ContentAndMedia {

            ...

        }
        
        @Steps {
        
            ...

        }    
    }
}
````

### 检验读者的知识

在教程页面的末尾，你可以选择使用 ``Assessments`` 指令创建一个测试读者知识的部分。评估部分包含一组多项选择题。如果读者答错了某道题，你可以提供一条提示，引导他们找到正确答案，以便再试一次。

```
@Tutorial(time: 30) {
    @Intro(title: "Creating Custom Sloths") {
        
        ...

    }
    
    @Section(title: "Create a new project and add SlothCreator") {
        @ContentAndMedia {
            
            ...

        }
        
        @Steps {
            
            ...

        }
    }
    
    ...

    @Assessments {
        @MultipleChoice {
            What element did you use to add space around and between your views?

            @Choice(isCorrect: false) {
                A state variable.

                @Justification(reaction: "Try again!") {
                    Remember, it's something you used to arrange views vertically.
                }
            }

            @Choice(isCorrect: true) {
                A VStack with trailing padding.

                @Justification(reaction: "That's right!") {
                    A VStack arranges views in a vertical line.
                }
            }

            @Choice(isCorrect: false) {
              
              ...
              
            }
        }
    }
}
```

要了解从头到尾创建一个简单教程项目的完整过程，请参阅 <doc:building-an-interactive-tutorial>。

### 包含的元素

教程页面可以包含以下项目：

- term ``Intro``: 显示在页面顶部、引人入胜的介绍文本，以及一张图片或一段视频。（**必需**）
- term ``Section``: 一组相关的步骤。（**必需**）
- term ``Assessments``: 测试读者对页面上所执行步骤掌握程度的评估。（**可选**）
- term ``Image``: 显示在页面上的图片。（**可选**）

## Topics

### 设置 Xcode 要求

- ``XcodeRequirement``

### 提供介绍

- ``Intro``

### 显示任务

- ``Section``

### 显示图片

- ``Image``

### 测试读者的知识

- ``Assessments``

## See Also

- <doc:building-an-interactive-tutorial>

<!-- Copyright (c) 2021-2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->
