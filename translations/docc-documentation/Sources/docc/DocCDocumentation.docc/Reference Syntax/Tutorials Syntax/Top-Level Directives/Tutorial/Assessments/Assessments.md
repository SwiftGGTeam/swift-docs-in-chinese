# ``docc/Assessments``

在教程页面的末尾测试读者的知识。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

使用 `Assessment` 指令在教程页面的末尾显示一个评估部分，帮助读者检验自己对你的 Swift 框架或包 API 的掌握程度。评估包含一组你使用 ``MultipleChoice`` 指令创建的多项选择题。如果读者答错了某道题，你可以提供一条提示，引导他们找到正确答案，以便再试一次。

```
@Tutorial(time: 30) {
    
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
                A `VStack` with trailing padding.

                @Justification(reaction: "That's right!") {
                    A `VStack` arranges views in a vertical line.
                }
            }

            @Choice(isCorrect: false) {
              
              ...
              
            }
        }  
    }
}
```

### 包含的元素

评估包含以下项目：

- term ``MultipleChoice``: 一道有多个可能答案的题目，用于测试读者对教程内容的掌握程度。好的做法是包含 3 到 4 道多项选择题。（**可选**）

### 容器元素

以下项目包含评估：

- ``Tutorial``

## Topics

### 定义题目

- ``MultipleChoice``

## See Also

- ``Tutorial``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
