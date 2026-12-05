# ``docc/Tutorials``

显示一个目录页面，供读者在交互式教程的各个页面之间导航。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - name: 教程的名称。它通常与你正在编写文档的 Swift 框架或包的名称一致。（**必需**）

## 概述

`Tutorials` 指令定义目录页面的结构，读者通过该页面导航，访问各个教程页面。

使用文本编辑器向你的文档目录添加一个教程目录文件。确保文件名以 `.tutorial` 结尾，然后将下面的模板复制并粘贴到编辑器中。将其中提供的占位内容替换为自定义内容。

``` 
@Tutorials(name: "SlothCreator") {
    @Intro(title: "Meet SlothCreator") {
        Create, catalog, and care for sloths using SlothCreator. 
        Get started with SlothCreator by building the demo app _Slothy_.
        
        @Image(source: slothcreator-intro, alt: "An illustration of 3 iPhones in portrait mode, displaying the UI of finding, creating, and taking care of a sloth in Slothy — the sample app that you build in this collection of tutorials.")
    }
    
    @Chapter(name: "SlothCreator Essentials") {
        @Image(source: chapter1-slothcreatorEssentials, alt: "A wireframe of an app interface that has an outline of a sloth and four buttons below the sloth. The buttons display the following symbols, from left to right: snowflake, fire, wind, and lightning.")
        
        Create custom sloths and edit their attributes and powers using SlothCreator.
        
        @TutorialReference(tutorial: "doc:Creating-Custom-Sloths")
    }
}
````

使用 `name` 参数指定整个教程的名称。该名称会出现在教程的各处，并在发布到网上时出现在教程的 URL 中。接下来，使用 ``Intro`` 指令，通过引人入胜的文字和图像向读者介绍你的教程。然后，使用 ``Chapter`` 指令引用分步讲解的页面。章节也可以包含图片。

### 对相关章节进行分组

如果你需要再增加一层组织结构，可以使用 ``Volume`` 指令将相关章节分为一组。卷也可以包含图片。

```
@Tutorials(name: "SlothCreator") {
    @Intro(title: "Meet SlothCreator") {
        
        ...
    }
    
    @Volume(name: "Getting Started") {
        Building sloths, caring for them, and interacting with them.
        
        @Chapter(name: "SlothCreator Essentials") {
            ...
        }
        
        @Chapter(name: "Basic Sloth Care") {
            ...
        }
        
        @Chapter(name: "Basic Sloth Interaction") {
            ...
        }
    }
    
    @Volume(name: "Climbing Higher") {
        Taking your sloths to the next level.
        
        @Chapter(name: "Powering Up") {
            ...
        }
    
        ...
    }
    
   ...
}
````

### 提供继续学习的资源

如果你的教程有相关资源，可以使用 ``Resources`` 指令来共享它们。

```
@Tutorials(name: "SlothCreator") {
    @Intro(title: "Meet SlothCreator") {
        
        ...
    }
    
    @Chapter(name: "SlothCreator Essentials") {
        ...
    }
    
    @Chapter(name: "Basic Sloth Care") {
        ...
    }
    
    @Chapter(name: "Basic Sloth Interaction") {
        ...
    }

    @Resources {
        Explore more resources for learning about sloths.

        @Videos(destination: "https://www.example.com/sloth-videos/") {
            Watch cute videos of sloths climbing, eating, and sleeping.

            - [Treetop Breakfast](https://www.example.com/sloth-videos/breakfast/)
            - [Slow Ascent](https://www.example.com/sloth-videos/climb/)
            - [Rest Time](https://www.example.com/sloth-videos/snoozing/)
        }

        @Downloads(destination: "https://www.example.com/images/sloth-wallpaper/") {
            Download the cutest sloth wallpaper for your iPhone, iPad, or Mac.
        }

    }
}
````

要逐步了解从头到尾创建一个简单教程项目的过程，请参阅 <doc:building-an-interactive-tutorial>。

### 包含的元素

目录页面可以包含以下项目：

- term ``Intro``: 显示在目录页面顶部、引人入胜的介绍文本，以及一张图片或一段视频。（**必需**）
- term ``Chapter``: 教程的一个章节，链接到各个教程页面。目录页面必须至少包含一个章节。（**可选**）
- term ``Resources``: 一个包含相关资源链接的部分，比如下载内容、示例代码和视频。（**可选**）
- term ``Volume``: 一组相关的章节。（**可选**）

## Topics

### 提供介绍

- ``Intro``

### 组织内容

- ``Chapter``
- ``Volume``

### 共享资源

- ``Resources``

## See Also

- <doc:building-an-interactive-tutorial>

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
