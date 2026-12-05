# Swift 中文文档

[docs.swift.org](https://docs.swift.org/latest/documentation/) 上 Swift 官方 DocC 文档的简体中文翻译，由 [SwiftGG 翻译组](https://swiftgg.team/) 维护。

在线阅读：**https://docs.swiftgg.team**

## 收录的文档

| 文档 | 中文版 | 英文原版 |
| --- | --- | --- |
| Swift 包管理器（SwiftPM） | [docs.swiftgg.team/documentation/packagemanagerdocs](https://docs.swiftgg.team/documentation/packagemanagerdocs/) | [docs.swift.org](https://docs.swift.org/latest/documentation/packagemanagerdocs/) |
| 迁移到 Swift 6 | [docs.swiftgg.team/documentation/migrationguide](https://docs.swiftgg.team/documentation/migrationguide/) | [swift.org](https://www.swift.org/migration/documentation/migrationguide/) |

文档首页（`/documentation/`）和侧边栏的分组、条目和顺序与 [docs.swift.org](https://docs.swift.org/latest/documentation/) 一致，由 [`hub.json`](hub.json) 生成：已有中文版的条目链接到中文页面，还没有中文版的链接到英文原版并标注「英文」。翻译完一份新文档后，把它加入构建脚本，并把 `hub.json` 中对应的条目改为 `local`。

URL 路径与英文原版保持一致：把 `docs.swift.org/latest` 换成 `docs.swiftgg.team` 就能找到对应的中文页面。

相关项目：

- [《Swift 编程语言》中文版](https://doc.swiftgg.team)（[仓库](https://github.com/SwiftGGTeam/the-swift-programming-language-in-chinese)）
- [Swift.org 中文站](https://swift.swiftgg.team)（[仓库](https://github.com/SwiftGGTeam/swift-org-website)）

## 本地预览

需要 macOS 和 Xcode（提供 `xcrun docc`）。

```sh
scripts/build.sh            # 构建到 _site/
cd _site && python3 -m http.server 8000
```

然后打开 <http://localhost:8000/documentation/>。

## 参与翻译

1. 先阅读 [术语表](TERMS.md)，保持用词一致。
2. 直接修改对应 `.docc` 目录下的 Markdown 文件，提交 Pull Request。
3. 翻译规则：
   - 代码块、命令、URL、符号链接（如 ``` ``Package`` ```）和 DocC 指令名保持原样；
   - `<doc:...>` 链接的目标不要改；如果翻译了被 `#锚点` 引用的标题，请同时更新引用处的锚点；
   - 不要修改文件名和 `Info.plist` 中的 `CFBundleDisplayName`，它们决定 URL 路径；
   - 中英文之间加空格，使用全角标点，称呼读者用「你」。
4. 提交前运行 `scripts/build.sh`，确认没有新的警告。

## 与上游同步

当前翻译对应的上游版本记录在 [UPSTREAM.md](UPSTREAM.md)。上游更新后，对比两个版本之间的差异，只翻译改动的部分。

## 许可证

与上游一致，采用 [Apache License 2.0](LICENSE.txt)（附 Runtime Library Exception）。
