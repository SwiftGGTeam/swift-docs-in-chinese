# ``docc/MultipleChoice``

定义一道题目及其多个可能的答案，用于教程页面的评估部分。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

使用 `MultipleChoice` 指令定义一道描述性的题目，在读者完成教程中的步骤后评估他们的掌握程度。多项选择题显示在教程页面的评估部分。请提供一道题目和若干选项。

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

多项选择题包含以下项目：

- term ``Choice``: 题目的一个可能答案，可以是正确的，也可以是错误的。建议包含 2 到 4 个选项。（**可选**）

### 容器元素

以下项目包含多项选择题：

- ``Assessments``

## Topics

### 提供选项

- ``Choice``

## See Also

- ``Tutorial``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
