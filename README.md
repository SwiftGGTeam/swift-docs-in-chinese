# Swift 中文文档

[docs.swift.org](https://docs.swift.org/latest/documentation/) 上 Swift 官方 DocC 文档的简体中文翻译，由 [SwiftGG 翻译组](https://swiftgg.team/) 维护。

在线阅读：**https://docs.swiftgg.team**

## 收录的文档

| 文档 | 中文版 | 英文原版 |
| --- | --- | --- |
| Swift 编程语言 | [docs.swiftgg.team/latest/documentation/the-swift-programming-language](https://docs.swiftgg.team/latest/documentation/the-swift-programming-language/)（来自 [TSPL 中文版仓库](https://github.com/SwiftGGTeam/the-swift-programming-language-in-chinese)） | [docs.swift.org](https://docs.swift.org/latest/documentation/the-swift-programming-language/) |
| Swift 包管理器（SwiftPM） | [docs.swiftgg.team/latest/documentation/packagemanagerdocs](https://docs.swiftgg.team/latest/documentation/packagemanagerdocs/) | [docs.swift.org](https://docs.swift.org/latest/documentation/packagemanagerdocs/) |
| 迁移到 Swift 6 | [docs.swiftgg.team/latest/documentation/migrationguide](https://docs.swiftgg.team/latest/documentation/migrationguide/) | [docs.swift.org](https://docs.swift.org/latest/documentation/migrationguide/) |

## 构建方式

站点直接使用 docs.swift.org 自己的构建流程 [swiftlang/docs](https://github.com/swiftlang/docs)（`release/6.4.x` 分支，对应 docs.swift.org/latest），所以内容、侧边栏、首页和官方完全一致；只是把已经翻译的文档换成中文版。还没有翻译的文档照常从上游构建，显示英文，侧边栏中标注「英文」。

- [`zh.json`](zh.json)：上游分支、侧边栏的中文名称、首页标题，以及要换成中文版仓库的来源（TSPL 用 SwiftGG 的中文版仓库）。
- [`translations/`](translations)：按 swiftlang/docs 的 `sources.json` 中的来源 id 存放的中文翻译，目录结构与该来源的仓库一致，构建时整体替换上游的 `.docc` 目录。
- [`overrides/common/`](overrides/common)：替换上游的页眉、页脚模板。
- [`scripts/prepare.py`](scripts/prepare.py)：把以上内容应用到 swiftlang/docs 的检出目录上；[`scripts/build.sh`](scripts/build.sh) 检出上游、应用中文化并调用上游的 `build_docs.py`。

与 docs.swift.org 一样每天自动构建一次，英文部分随上游更新。

URL 路径与官方一致：把 `docs.swift.org` 换成 `docs.swiftgg.team` 就能找到对应页面。

**翻译一份新文档**：在 `translations/<来源 id>/` 下按上游仓库的目录结构放入翻译后的 `.docc` 目录，并去掉 `zh.json` 中该条目名称后的「（英文）」。

相关项目：

- [《Swift 编程语言》中文版](https://doc.swiftgg.team)（[仓库](https://github.com/SwiftGGTeam/the-swift-programming-language-in-chinese)）
- [Swift.org 中文站](https://swift.swiftgg.team)（[仓库](https://github.com/SwiftGGTeam/swift-org-website)）

## 本地预览

需要 Swift 6.4 工具链、git 和 python3（macOS 上装好 Xcode 即可）。完整构建会检出并构建二十多个上游仓库，耗时较长。

```sh
scripts/build.sh            # 构建到 _site/
python3 -m http.server 8000 --directory _site
```

然后打开 <http://localhost:8000/latest/documentation/>。

只检查某一份翻译能否构建时，可以只构建这一个来源：

```sh
python3 scripts/prepare.py .work/docs   # 先运行一次 scripts/build.sh 以检出上游
python3 .work/docs/scripts/build_docs.py --only swiftpm --output-dir /tmp/out --workspace .work/workspace
```

## 参与翻译

1. 先阅读 [术语表](TERMS.md)，保持用词一致。
2. 直接修改 `translations/` 下对应 `.docc` 目录中的 Markdown 文件，提交 Pull Request。
3. 翻译规则：
   - 代码块、命令、URL、符号链接（如 ``` ``Package`` ```）和 DocC 指令名保持原样；
   - `<doc:...>` 链接的目标不要改；如果翻译了被 `#锚点` 引用的标题，请同时更新引用处的锚点；
   - 不要修改文件名和 `Info.plist` 中的 `CFBundleDisplayName`，它们决定 URL 路径；
   - 中英文之间加空格，使用全角标点，称呼读者用「你」。
4. 提交 Pull Request 后，CI 会完整构建一次，确认能正常构建。

## 与上游同步

当前翻译对应的上游版本记录在 [UPSTREAM.md](UPSTREAM.md)。上游更新后，对比两个版本之间的差异，只翻译改动的部分。

## 许可证

与上游一致，采用 [Apache License 2.0](LICENSE.txt)（附 Runtime Library Exception）。
