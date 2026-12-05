# 附件

<!--
This source file is part of the Swift.org open source project

Copyright (c) 2024–2025 Apple Inc. and the Swift project authors
Licensed under Apache License v2.0 with Runtime Library Exception

See https://swift.org/LICENSE.txt for license information
See https://swift.org/CONTRIBUTORS.txt for Swift project authors
-->

将值附加到测试上，以帮助诊断问题和收集反馈。

## 概述

将字符串和文件等值附加到测试上。实现 ``Attachable`` 协议，即可创建你自己的可附加类型。

### 附加数据或字符串

如果你的测试生成了想要保存为附件的编码数据，可以调用 ``Attachment/record(_:named:sourceLocation:)``。

```swift
struct SalesReport { ... }

@Test func `sales report adds up`() async throws {
  let salesReport = await generateSalesReport()
  try salesReport.validate()
  let bytes: [UInt8] = try salesReport.convertToCSV()
  Attachment.record(bytes, named: "sales report.csv")
}
```

你可以附加 [`Array<UInt8>`](https://developer.apple.com/documentation/swift/array)、[`ContiguousArray<UInt8>`](https://developer.apple.com/documentation/swift/contiguousarray)、[`ArraySlice<UInt8>`](https://developer.apple.com/documentation/swift/arrayslice) 或 [`Data`](https://developer.apple.com/documentation/foundation/data) 的实例，因为这些类型会自动遵循 ``Attachable``。

你也可以附加 [`String`](https://developer.apple.com/documentation/swift/string) 或 [`Substring`](https://developer.apple.com/documentation/swift/substring) 的实例。测试库会将附加的字符串视为 UTF-8 文本文件。如果你想使用其他编码将字符串保存为附件，请使用 [`data(using:allowLossyConversion:)`](https://developer.apple.com/documentation/swift/stringprotocol/data(using:allowlossyconversion:)) 将其转换为 [`Data`](https://developer.apple.com/documentation/foundation/data)，然后附加转换得到的数据，而不是原始字符串。

### 附加可编码的值

如果你想保存为附件的值遵循 [`Encodable`](https://developer.apple.com/documentation/swift/encodable) 或 [`NSSecureCoding`](https://developer.apple.com/documentation/foundation/nssecurecoding)，你可以扩展它，为其添加对 ``Attachable`` 的遵循。当你导入 [Foundation](https://developer.apple.com/documentation/foundation) 模块时，测试库会自动为同样遵循 [`Encodable`](https://developer.apple.com/documentation/swift/encodable) 或 [`NSSecureCoding`](https://developer.apple.com/documentation/foundation/nssecurecoding) 的类型提供 ``Attachable`` 的默认实现。

```swift
import Testing
import Foundation

struct SalesReport { ... }
extension SalesReport: Encodable, Attachable {}

@Test func `sales report adds up`() async throws {
  let salesReport = await generateSalesReport()
  try salesReport.validate()
  Attachment.record(salesReport, named: "sales report.json")
}
```

- Important: 只有当你的测试 target 导入了 [Foundation](https://developer.apple.com/documentation/foundation) 模块时，测试库才会提供这些默认实现。

### 附加可传输的值

如果你想保存为附件的值遵循 [`Transferable`](https://developer.apple.com/documentation/CoreTransferable/Transferable)，那么当你导入 [Core Transferable](https://developer.apple.com/documentation/coretransferable) 模块时，就可以用它创建一个 ``Attachment`` 实例。

```swift
import Testing
import CoreTransferable

struct SalesReport { ... }
extension SalesReport: Encodable, Attachable {}

@Test func `sales report adds up`() async throws {
  let salesReport = await generateSalesReport()
  try salesReport.validate()
  let attachment = try await Attachment(exporting: salesReport)
  Attachment.record(attachment)
}
```

- Important: 只有当你的测试 target 导入了 [Core Transferable](https://developer.apple.com/documentation/coretransferable) 模块时，测试库才会提供这个 ``Attachment`` 构造器。

当你从可传输的值创建附件时，测试库会调用该值的 [`exported(as:)`](https://developer.apple.com/documentation/coretransferable/transferable/exported(as:)) 函数。默认情况下，测试库会调用该值的 [`exportedContentTypes(_:)`](https://developer.apple.com/documentation/coretransferable/transferable/exportedcontenttypes(_:)) 函数，并使用返回结果中第一个遵循 [`UTType.data`](https://developer.apple.com/documentation/uniformtypeidentifiers/uttype-swift.struct/data) 的内容类型。如果你想为附件使用其他格式，可以在创建附件时传入该可附加值所支持的另一种内容类型。

```swift
let attachment = try await Attachment(exporting: salesReport, as: .pdf)
```

### 附加文件和目录

如果你想将某个文件保存为附件，可以使用它的文件 URL 来附加它。测试库需要先读取或映射该文件，才能将其附加到你的测试上，而这些操作可能会失败，因此你需要在记录之前显式创建一个 ``Attachment`` 实例。

```swift
import Foundation

@Test func `sales report adds up`() async throws {
  let salesReport = await generateSalesReport()
  try salesReport.validate()
  let salesReportURL = try salesReport.save()
  let attachment = try await Attachment(contentsOf: salesReportURL)
  Attachment.record(attachment)
}
```

你也可以使用目录的文件 URL 将其附加到测试上。当你将目录附加到测试上时，测试库会创建一个包含该目录内容的 ZIP 文件，然后附加这个 ZIP 文件来代替该目录。

### 附加图像

你可以将以下系统提供的图像类型的实例附加到测试上：

| 平台 | 支持的类型 |
|-|-|
| macOS | [`CGImage`](https://developer.apple.com/documentation/coregraphics/cgimage)、[`CIImage`](https://developer.apple.com/documentation/coreimage/ciimage)、[`NSImage`](https://developer.apple.com/documentation/appkit/nsimage) |
| iOS、tvOS 和 visionOS | [`CGImage`](https://developer.apple.com/documentation/coregraphics/cgimage)、[`CIImage`](https://developer.apple.com/documentation/coreimage/ciimage)、[`UIImage`](https://developer.apple.com/documentation/uikit/uiimage) |
| watchOS | [`CGImage`](https://developer.apple.com/documentation/coregraphics/cgimage)、[`UIImage`](https://developer.apple.com/documentation/uikit/uiimage) |
| Windows | [`HBITMAP`](https://learn.microsoft.com/en-us/windows/win32/gdi/bitmaps)、[`HICON`](https://learn.microsoft.com/en-us/windows/win32/menurc/icons)、[`IWICBitmapSource`](https://learn.microsoft.com/en-us/windows/win32/api/wincodec/nn-wincodec-iwicbitmapsource)（包括 Windows Imaging Component 声明的其子类） |

将图像附加到测试上时，除了首选名称之外，你还可以指定要使用的图像格式。

```swift
struct SalesReport { ... }

@Test func `sales report adds up`() async throws {
  let salesReport = await generateSalesReport()
  let image = try salesReport.renderTrendsGraph()
  Attachment.record(image, named: "sales report", as: .png)
}
```

如果在将图像附加到测试上时没有指定图像格式，测试库会根据你传入的首选名称来选择要使用的格式。

### 附加其他值

如果你有一个值，在将其保存为附件时需要自定义的编码表示，请实现 ``Attachable/withUnsafeBytes(for:_:)``。该函数的实现会调用其 `body` 参数并传入 `self` 的编码表示；如果发生失败，则抛出一个表示该失败的错误。

```swift
struct SalesReport { ... }

extension SalesReport: Attachable {
  borrowing func withUnsafeBytes<R>(
    for attachment: borrowing Attachment<Self>,
    _ body: (UnsafeRawBufferPointer) throws -> R
  ) throws -> R {
    let bytes = try salesReport.convertToCSV() // might fail to convert to CSV
    try bytes.withUnsafeBytes { buffer in // rethrows any error from `body`
      try body(buffer)
    }
  }
}
```

如果你的类型遵循 [`Sendable`](https://developer.apple.com/documentation/swift/sendable)，测试库会等到需要保存附件时才调用这个函数。如果你的类型*不*遵循 [`Sendable`](https://developer.apple.com/documentation/swift/sendable)，测试库会在你记录附件时立即调用这个函数。

#### 自定义附件行为

如果你能事先可靠地估计出编码表示的大小，请实现 ``Attachable/estimatedAttachmentByteCount``。测试库会将这个属性的值作为提示，用于优化内存和磁盘的使用。

```swift
extension SalesReport: Attachable {
  ...

  var estimatedAttachmentByteCount: Int? {
    return self.entries.count * 123
  }
}
```

如果你想在保存附件时自定义其名称，也可以实现 ``Attachable/preferredName(for:basedOn:)``。

```swift
extension SalesReport: Attachable {
  ...

  borrowing func preferredName(
    for attachment: borrowing Attachment<Self>,
    basedOn suggestedName: String
  ) -> String {
    if suggestedName.contains(".") {
      // The name already contains a path extension, so don't append another.
      return suggestedName
    }

    // Append ".csv" to the name so the resulting file opens as a spreadsheet.
    return "\(suggestedName).csv"
  }
}
```

### 在测试运行结束后检查附件

默认情况下，测试库会在你调用 ``Attachment/record(_:sourceLocation:)`` 或 ``Attachment/record(_:named:sourceLocation:)`` 时立即保存你的附件。在测试运行结束后，你可以访问已保存的附件：

- 使用 Xcode 时，你可以从测试报告中访问附件。
- 使用 Visual Studio Code 时，测试库默认会将附件保存到 `.build/attachments`。Visual Studio Code 会在其 Tests Results 面板中报告各个附件的路径。
- 使用 Swift 包管理器的 `swift test` 命令时，你可以传入 `--attachments-path` 选项。测试库会将附件保存到指定的目录中。

  如果你没有传入 `--attachments-path` 选项，测试库不会保存你记录的任何附件。


## Topics

### 将值附加到测试

- ``Attachment``
- ``Attachable``
- ``AttachableWrapper``


<!-- TODO: set up DocC content for overlays if possible
### 将文件附加到测试

- ``Attachment/init(contentsOf:named:sourceLocation:)``
-->

### 将图像附加到测试

- ``AttachableAsImage``
- ``AttachableImageFormat``
- ``Attachment/init(_:named:as:sourceLocation:)``
- ``Attachment/record(_:named:as:sourceLocation:)``
