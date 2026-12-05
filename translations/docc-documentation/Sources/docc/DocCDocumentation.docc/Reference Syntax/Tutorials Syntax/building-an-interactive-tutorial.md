# 构建交互式教程

为你的 Swift 框架或包构建分步引导式的学习体验。

## 概述

教程通过交互式的教学内容扩展你的 Swift 框架或包的参考文档。要创建教程，请添加一个目录以及若干教程页面，这些页面带领读者完成编码练习，从而讲授你的 API。

![两幅示意图，分别代表教程中的不同页面。左侧是目录页面的示意图，右侧是教程页面的示意图。](building-tutorial)

### 确定教程的范围

好的教程始于一份精心设计的教学计划。在决定教程涵盖哪些内容时，请执行以下操作：

* 确定你的受众。决定你面向的是新手开发者还是经验丰富的程序员。考虑你期望读者在开始学习教程之前具备哪些技能。了解你的受众，有助于你按照他们的知识和经验水平来写作。

* 确定教学目标。考虑读者在学完你的教程后需要能够做到什么。列出你期望读者学到的所有内容的大纲，然后根据大纲来组织教程的各个部分。

* 确定范围。思考读者为了学习你所确定的概念，实际上要做些什么。教程需要引人入胜，并能带来成就感。确定读者可以执行的具体任务以及可以构建的项目。

### 准备代码项目

要为教程准备你的框架或包项目，你需要一个文档目录。如果你的代码库文件夹中没有文档目录，请在 <doc:documenting-a-swift-framework-or-package> 中了解如何添加。在文档目录中，为教程内容添加一个文件夹。默认情况下，文档目录包含一个 Resources 文件夹，你可以在这里放置教程图片、代码清单文件和其他素材。

### 添加目录页面

目录页面用于交代背景并向读者介绍你的教程。它需要提供足够的信息，让读者在开始执行教程步骤之前，就能透彻理解你的 API 的作用。目录还会将教程页面组织成章节，方便读者浏览并导航到这些页面。

使用文本编辑器和下面的代码清单，创建一个名为 `Table Of Contents.tutorial` 的目录文件。

```
@Tutorials(name: "Add the name of your tutorial here. This usually matches your framework name.") {
    @Intro(title: "Add a title for your introduction here.") {
        Add engaging introduction text here.
        
        @Image(source: toc-introduction-image-filename, alt: "Add an accessible description for your image here.")
    }
    
    @Chapter(name: "Add a chapter title here.") {
        Add chapter text here.
        
        @Image(source: chapter-image-filename-here, alt: "Add an accessible description for your image here.")
        
        @TutorialReference(tutorial: "doc:tutorial-page-file-name-here")
        @TutorialReference(tutorial: "doc:another-tutorial-page-file-name-here")
    }

    @Chapter(name: "Add the next chapter title here.") {
    }
}
````

代码清单的顶层包含一个 ``Tutorials`` 指令。这个指令及其包含的指令定义了页面的结构。

重命名目录文件，并将占位内容替换为你的自定义内容。使用 ``Intro`` 指令，通过引人入胜的文字和图像向读者介绍你的教程。接下来，使用 ``Chapter`` 指令引用分步讲解的页面。

有关目录页面的更多信息，请参阅 ``Tutorials``。

### 添加分步讲解页面

教程页面提供操作说明，带领读者以贴近实际的方式使用你的 API。一个教程项目可以只包含一个教程页面，也可以包含多个。使用你喜欢的编辑器创建一个新的教程页面。为文件命名并加上 `.tutorial` 扩展名，然后将下面的模板复制到文件中。

```
@Tutorial(time: number) {
    @Intro(title: "Add the name of your title here.") {
        Add engaging introduction text here.
        
        @Image(source: intro-image-filename-here, alt: "Add an accessible description for your image here.")
    }
    
    @Section(title: "Add the name of your section here.") {
        @ContentAndMedia {
            Add engaging section text here.
            
            @Image(source: section-image-filename-here, alt: "Add an accessible description for your image here.")    
        }
        
        @Steps {
            @Step {
                Add engaging step 1 text here.

                @Image(source: step-1-image-filename-here, alt: "Add an accessible description for your step here.")
            }
            
            @Step {
                Add code for step 1 here.

                @Code(name: "code-display-name-here", file: "step-1-code-image-filename-here.jpg")
            }
        }
    }
}
```

将占位内容替换为你的自定义内容。使用 ``Intro`` 指令向读者介绍页面内容，使用 ``Steps`` 指令定义读者要遵循的步骤，并使用 ``Section`` 指令将步骤组织成相关的分组。例如，你的教程可以包含一个带领读者创建某样东西的步骤小节，以及另一个带领读者对其进行自定义的小节。在每个教程页面的末尾，你可以选择使用 ``Assessments`` 指令测试读者的知识。要了解如何为步骤提供代码，请参阅 ``Code`` 指令。

```
@Tutorial(time: 20) {
    @Intro(title: "Add a title for your tutorial page here.") {
        Add engaging introduction text here.
        
        @Image(source: tutorial-introduction-image-filename, alt: "Add an accessible description for your image here.")
    }
    
    @Section(title: "Add a section title here") {
        @ContentAndMedia {
            Add some content here to introduce the steps that follow.
            
            @Image(source: section-image-filename, alt: "Add an accessible description for your image here.")
        }
        
        @Steps {
            @Step {
                Provide text for a step here.
                @Image(source: step1-image-filename, alt: "Add an accessible description for your image here.")
            }
            @Step {
                Provide text for another step here.
                @Image(source: step2-image-filename, alt: "Add an accessible description for your image here.")
            }
        }
    }

    @Assessments {
        @MultipleChoice {
            Add a question to test the reader's knowledge here.

            @Choice(isCorrect: false) {
                Add an incorrect answer here.

                @Justification(reaction: "Try again!") {
                    Add a hint that helps direct the reader to the right answer.
                }
            }

            @Choice(isCorrect: true) {
                Add the correct answer here.

                @Justification(reaction: "That's right!") {
                    Add some text that reinforces the right answer.
                }
            }

            @Choice(isCorrect: false) {
                Add another incorrect answer here.

                @Justification(reaction: "Try again!") {
                    Add another hint that helps direct the reader to the right answer.
                }
            }
        }
    }
}
```

对其他教程页面重复上述过程，并记得将你创建的每个页面添加到目录中。

有关教程页面的更多信息，请参阅 ``Tutorial``。

### 引用图片和视频

将教程中引用的所有图片和视频添加到文档目录的 Resources 文件夹中。由于 DocC 按名称引用这些媒体文件，它们的名称必须唯一。有关支持的媒体文件格式、变体和命名约定，请参阅 ``Image`` 和 ``Video``。

- Tip: 为了区分教程媒体与参考文档媒体，你可以为媒体文件添加类似 *tutorial\_* 的前缀。

### 查看教程

要查看教程，请调用以下命令来编译它：

```
docc preview MyPackage.docc --fallback-display-name MyPackage --fallback-bundle-identifier com.example.MyPackage --fallback-bundle-version 1
```

DocC 会编译你的文档目录并生成教程。从终端复制 URL 并粘贴到浏览器中，即可查看教程。


在 <doc:distributing-documentation-to-other-developers> 中了解如何共享你的文档。

<!-- Copyright (c) 2021-2025 Apple Inc and the Swift Project authors. All Rights Reserved. -->
