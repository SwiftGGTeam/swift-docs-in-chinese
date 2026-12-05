# 根据副作用命名

根据函数和方法的副作用来为它们命名。

## 概述

* 没有副作用的函数和方法，读起来应该像名词短语，例如 `x.distance(to: y)`、`i.successor()`。

* 有副作用的函数和方法，读起来应该像祈使式的动词短语，例如 `print(x)`、`x.sort()`、`x.append(y)`。

* 一致地为可变/非可变方法对命名。一个可变方法通常会有一个语义相似的非可变变体，但该变体返回一个新值，而不是就地更新实例。

  * 当操作很自然地由动词描述时，可变方法使用该动词的祈使形式，非可变的对应方法则加上“ed”或“ing”后缀来命名。

    |可变|非可变|
    |-|-|
    |`x.sort()`|`z = x.sorted()`|
    |`x.append(y)`|`z = x.appending(y)`|

    * 优先使用动词的过去[分词](https://en.wikipedia.org/wiki/Participle)（通常是加上“ed”）来命名非可变变体：

      ```swift
      /// Reverses `self` in-place.
      mutating func reverse()

      /// Returns a reversed copy of `self`.
      func revers**ed**() -> Self
      ...
      x.reverse()
      let y = x.reversed()
      ```

    * 当动词带有直接宾语，加“ed”不合语法时，使用动词的现在[分词](https://en.wikipedia.org/wiki/Participle)，即加上“ing”，来命名非可变变体。

      ```swift
      /// Strips all the newlines from `self`
      mutating func stripNewlines()

      /// Returns a copy of `self` with all the newlines stripped.
      func strip**ping**Newlines() -> String
      ...
      s.stripNewlines()
      let oneLine = t.strippingNewlines()
      ```

  * 当操作很自然地由名词描述时，非可变方法使用该名词，可变的对应方法则加上“form”前缀来命名。

    |非可变|可变|
    |-|-|
    |`x = y.union(z)`|`y.formUnion(z)`|
    |`j = c.successor(i)`|`c.formSuccessor(&i)`|
