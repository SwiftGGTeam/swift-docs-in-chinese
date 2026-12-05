# 运行和调试测试

在测试资源管理器中查看测试结果。


## 概述

在 VS Code 的[测试资源管理器（Test Explorer）](https://code.visualstudio.com/docs/debugtest/testing)中查看、运行和调试你的包所包含的测试。

![Visual Studio Code 中测试资源管理器窗格的截图，显示选中的 5 个测试已运行并通过。](test-explorer.png)

测试资源管理器会列出你所有的 [Swift Testing](https://developer.apple.com/xcode/swift-testing/) 和 [XCTest](https://developer.apple.com/documentation/xctest) 测试。这些测试先按包分组，再按测试 target 分组，最后按 XCTestCase 类分组。在测试资源管理器中，你可以发起一次测试运行，调试一次测试运行；如果你已经打开了某个文件，还可以快速跳转到某个测试的源代码。

## 带覆盖率运行测试

测试覆盖率衡量的是你的代码有多少被测试所覆盖。它表明在运行测试时，有多少行代码实际被执行了，又有多少行没有被执行。如果某行代码没有被测试执行，那么它就没有经过测试，你也许需要扩展你的测试。

Swift 扩展与 VS Code 的代码覆盖率 API 集成，记录哪些代码被测试命中、哪些没有被命中。

![测试资源管理器的截图，鼠标悬停在“Run Tests With Coverage”按钮上。](coverage-run.png)

执行一次代码覆盖率运行后，主侧边栏的一个区域中会显示覆盖率报告。该报告列出项目中的所有源文件，以及每个文件中被测试命中的代码行所占的百分比。你可以点击每个文件，在代码编辑器中打开它。如果你关闭了报告，随时可以通过运行 `Test: Open Coverage` 命令重新打开它。

![Test Coverage 视图的截图，显示每个源文件的代码覆盖百分比。](coverage-report.png)

生成代码覆盖率后，被覆盖文件中的行号会根据该行在测试运行期间是否被执行而显示为红色或绿色。将鼠标悬停在行号上会显示每一行被执行的次数。点击悬停在行号上时出现的“Toggle Inline Coverage”链接，可以让这些信息保持可见。

![文本编辑器的截图，其中的 Swift 代码以绿色高亮，表示它在测试中已被执行。](coverage-render.png)
