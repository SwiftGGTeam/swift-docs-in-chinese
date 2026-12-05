# ``docc/Choice``

为教程页面评估部分中的多项选择题定义单个选项。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - isCorrect: 布尔值 `true` 或 `false`，表示该选项是正确答案还是错误答案。（**必需**）

## 概述

使用 `Choice` 指令为教程中的多项选择评估题定义单个可能的答案。使用 `isCorrect` 参数表示该选项是正确答案还是错误答案。然后，使用 ``Justification`` 指令解释原因。你还可以选择为选项显示一张图片。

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

            ...
           
        }
    }
}
```

### 包含的元素

选项可以包含以下项目：

- term ``Justification``: 解释该选项为何正确或错误的文本。（**必需**）
- term ``Image``: 随选项一起显示的图片。（**可选**）

### 容器元素

以下项目必须包含选项：

- ``MultipleChoice``

## Topics

### 对选项作出反馈

- ``Justification``

### 显示图片

- ``Image``

## See Also

- ``Assessments``
- ``Tutorial``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
