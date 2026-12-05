# ``docc/Comment``

记录一条在渲染后的文档中不可见的作者注释。

@Metadata {
    @DocumentationExtension(mergeBehavior: override)
}

## 概述

使用注释指令，在参考文档或教程中加入作者备注，例如提醒自己补充更多内容。构建文档时，DocC 会忽略注释，它们不会出现在渲染后的内容中。

```markdown
@Comment {
    Add lots more photos of sloths here!
} 
````

<!-- Copyright (c) 2021 Apple Inc and the Swift Project authors. All Rights Reserved. -->
