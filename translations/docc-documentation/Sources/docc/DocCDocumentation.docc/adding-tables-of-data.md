# 添加数据表格

将信息排列成行和列。

## 概述

要向文档添加表格，请另起一个段落，并添加以下必需的元素，每个元素各占一行：

* 表头，包含每一列的标题文本，用竖线（`|`）分隔
* 分隔行，每一列至少包含 3 个连字符（`-`），用竖线分隔
* 一行或多行表格单元格，每个包含格式化内容的单元格之间用竖线分隔
 
```md
Sloth speed  | Description                          
------------ | ------------------------------------- 
`slow`       | Moves slightly faster than a snail  
`medium`     | Moves at an average speed           
`fast`       | Moves faster than a hare            
`supersonic` | Moves faster than the speed of sound
```

上面的示例标记定义了下面显示的表格。每一列的宽度只与其最宽的单元格相同，表格的宽度也只等于各列宽度之和。

Sloth speed  | Description                          
------------ | ------------------------------------- 
`slow`       | Moves slightly faster than a snail  
`medium`     | Moves at an average speed           
`fast`       | Moves faster than a hare            
`supersonic` | Moves faster than the speed of sound

你不需要填充单元格来对齐列分隔符（`|`）。不过，这样做可能会让表格的*标记*更易于阅读，尤其是对于大型或复杂的表格。

你也可以使用下面所示的标记定义同一个表格。为了便于阅读，其他所有示例都会使用经过填充的单元格。

```md
Sloth speed|Description
---|---
`slow`|Moves slightly faster than a snail
`medium`|Moves at an average speed
`fast`|Moves faster than a hare
`supersonic`|Moves faster than the speed of sound
```

如果你觉得这样的表格标记更易于阅读，可以添加开头和（或）结尾的竖线（`|`）。这不会影响页面上渲染出的表格。每一行的开头和结尾竖线*可以*不一致，但这样做可能会让人更难辨认表格的结构。

```md
| Sloth speed  | Description                          |                         
| ------------ | ------------------------------------ |
| `slow`       | Moves slightly faster than a snail   | 
| `medium`     | Moves at an average speed            |  
| `fast`       | Moves faster than a hare             |
| `supersonic` | Moves faster than the speed of sound |
```

表格单元格的内容支持与其他文本相同的样式属性，也支持指向其他内容（包括符号）的链接。如果表格单元格的内容中包含竖线（`|`），你需要在竖线字符前加一个反斜杠（`\`）进行转义。有关设置文本样式的更多信息，请参阅[以粗体、斜体和代码字体设置文本格式](doc:formatting-your-documentation-content#以粗体、斜体和代码字体设置文本格式)。

> Note: 表格单元格只能包含单行格式化内容。表格单元格中不支持列表、旁注、代码块、标题和指令。

### 对齐列中的内容

默认情况下，所有表格列都会将内容与前缘对齐。要更改某一列的水平对齐方式，请修改表格的分隔行，在该列的连字符（`-`）周围添加冒号（`:`）：在连字符之前添加表示前缘对齐，在连字符之前*和*之后都添加表示居中对齐，在连字符之后添加表示后缘对齐。

前缘对齐 | 居中对齐 | 后缘对齐
:------- | :------: | --------:
`:-----` | `:----:` | `-----:` 
![四个不同的矩形块，左边缘对齐](table-align-leading) | ![四个不同的矩形块，中心水平对齐](table-align-center) | ![四个不同的矩形块，右边缘对齐](table-align-trailing) 

### 跨列合并单元格

默认情况下，每个表格单元格宽一列、高一行。要让一个表格单元格跨越多列，请在该单元格内容后面紧挨着放置两个或更多列分隔符（`|`）。如果跨列单元格是一行中的最后一个或唯一一个元素，你需要为该行添加额外的结尾竖线（`|`），否则 DocC 会认为该行末尾还有一个额外的空单元格。例如：

@Row {
  @Column {
    ```md
    First | Second | Third |
    ----- | ------ | ----- |
    One           || Two   |
    Three | Four          ||
    Five                 |||
    ```  
  }
  @Column {
    First | Second | Third |
    ----- | ------ | ----- |
    One           || Two   |
    Three | Four          ||
    Five                 |||
  }
}

> Tip: 如果在跨列合并单元格时一致地使用结尾竖线，你可能会发现更容易从标记中辨认出表格的结构。

跨列单元格的水平对齐方式由它所跨越的最左边一列决定。在下面的示例中，从左到右依次为：

 - 单元格“One”和“Five”使用前缘对齐，因为它们都跨越了第一列
 - 单元格“Four”使用居中对齐，因为它跨越了第二列
 - 单元格“Two”使用后缘对齐，因为它跨越了第三列

@Row {
  @Column {
    ```md
    Leading | Center | Trailing |
    :------ | :----: | -------: |
    One             || Two      |
    Three   | Four             ||
    Five                      |||
    ```  
  }
  @Column {
    Leading | Center | Trailing |
    :------ | :----: | -------: |
    One             || Two      |
    Three   | Four             ||
    Five                      |||
  }
}

### 跨行合并单元格

要让一个表格单元格跨越多行，请在第一行中写入该单元格的内容，并在其下方的一个或多个单元格中写入单个脱字符（`^`）。例如：

@Row {
  @Column {
    ```md
    First | Second | Third | Fourth 
    ----- | ------ | ----- | ------
    One   | Two    | Three | Four
    ^     | Five   | ^     | Six
    Seven | ^      | ^     | Eight
    ```
  }
  @Column {
    First | Second | Third | Fourth 
    ----- | ------ | ----- | ------
    One   | Two    | Three | Four
    ^     | Five   | ^     | Six
    Seven | ^      | ^     | Eight
  }
}

结合使用这两种语法，表格单元格可以同时跨越多列和多行。例如：

@Row {
  @Column {
    ```md
    First | Second | Third 
    ----- | ------ | ----- 
    One           || Two   
    ^             || Three 
    ```  
  }
  @Column {
    First | Second | Third 
    ----- | ------ | ----- 
    One           || Two   
    ^             || Three 
  }
}

<!-- Copyright (c) 2024 Apple Inc and the Swift Project authors. All Rights Reserved. -->
