# ``docc/Steps``

定义读者在教程页面上执行的一组任务。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

使用 `Steps` 指令定义读者在教程页面上执行的一组任务。

![教程页面上三个步骤的屏幕截图。](3)

每个步骤都包含说明文本，以及一段代码清单、一张图片或一段视频。

```
@Tutorial(time: 30) {
    
    ...
    
    @Section(title: "Create a Swift Package") {
        @ContentAndMedia {

            ...

        }
        
        @Steps {
            @Step {
                Create a new directory named `SwiftPackage`.
                
                @Code(name: "CreateDirectory.sh", file: 01-create-dir.sh) {
                    @Image(source: preview-01-create-directory.png, alt: "A screenshot from the command-line showing creating the directory using the `mkdir SwiftPackage` command.")
                }
            }    

        @Step {
            Change into the new directory.
            
            @Code(name: "ChangeDirectory.sh", file: 02-change-directory.sh) {
                @Image(source: preview-02-change-directory.png, alt: "A screenshot from the command-line showing changing into the directory using the `cd SwiftPackage` command.")
            }
        }    

            @Step {
                Create a new Swift Package.
                
                @Code(name: "Package.swift", file: 03-create-package.sh) {
                    @Image(source: preview-03-create-package.png, alt: "A screenshot from the command-line showing Swift Package creation using the `swift package init` command.")
                }
            }    
            
            ...

        }
    }
}
````

### 包含的元素

一组步骤可以包含以下一个或多个项目：

- term ``Step``: 读者执行的单个任务。（**可选**）

### 容器元素

以下项目可以包含一组步骤：

- ``Section``

## Topics

### 添加单个步骤

- ``Step``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
