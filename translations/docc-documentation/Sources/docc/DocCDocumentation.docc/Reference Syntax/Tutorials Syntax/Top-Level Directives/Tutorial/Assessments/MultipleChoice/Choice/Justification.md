# ``docc/Justification``

显示一段文本，解释所选的多项选择答案为何正确或错误。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

- Parameters:
    - reaction: 清晰简洁地表明答案正确与否的文本，例如“Correct!”或“Sorry, try again.”。（**必需**）

## 概述

当读者在教程的多项选择评估题中选择一个答案时，使用 `Justification` 指令显示反馈。使用 `reaction` 参数简要表明该选项正确与否。然后，提供一些更具描述性的文本来解释原因。如果答案错误，可以考虑同时提供一条提示，让读者可以再试一次。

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

### 容器元素

以下项目必须包含解释：

- ``Choice``

## See Also

- ``Assessments``
- ``Tutorial``

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
