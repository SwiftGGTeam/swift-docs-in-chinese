# 入门

了解如何创建和使用 Swift 包。

## 概述

为了更全面地展示 Swift 包管理器的功能，下面的示例由三个相互依赖的包组成，你可以逐一探索：

- [PlayingCard](https://github.com/apple/example-package-playingcard)——定义了 PlayingCard、Suit 和 Rank 类型。
- [DeckOfPlayingCards](https://github.com/apple/example-package-deckofplayingcards)——定义了一个 Deck 类型，用于对 PlayingCard 值数组进行洗牌和发牌。
- [Dealer](https://github.com/apple/example-package-dealer)——定义了一个可执行文件，它会创建一个 DeckOfPlayingCards，洗牌，然后发出前 10 张牌。

本指南将向你展示如何创建一个将另一个库作为依赖的库，如何使用包管理器构建和测试代码，以及如何发布你自己的包。

### 创建库包

本示例首先使用一个现有的包，它表示标准 52 张一副扑克牌中的一张牌。这个名为 [PlayingCard](https://github.com/apple/example-package-playingcard) 的包可以通过 git 获取，它提供了一个库（`PlayingCard`），本指南会使用并扩展这个库。

本示例将创建 `DeckOfPlayingCards` 库，它提供一个表示一副牌的类型，以及与这副牌的常见交互，包括洗牌、计数和发牌。要新建一个库，首先创建一个空目录，然后在其中运行 `swift package init` 命令来初始化一个新包：
```bash
mkdir DeckOfPlayingCards
cd DeckOfPlayingCards
swift package init
```
包管理器创建的默认模板是库，你可以通过 `--type` 参数来控制模板类型。包的名称默认为你所创建目录的名称，可以通过 `swift package init` 命令的 `--name` 参数来覆盖。关于该命令选项的完整细节，请参阅 [swift package init 文档](https://docs.swiftgg.team/latest/documentation/packagemanagerdocs/packageinit)。

该模板会在目录中生成一个遵循 Swift 包默认约定的文件结构：
```bash
DeckOfPlayingCards
├── .gitignore
├── Package.swift
├── Sources
│   └── DeckOfPlayingCards
│       └── DeckOfPlayingCards.swift
└── Tests
    └── DeckOfPlayingCardsTests
        └── DeckOfPlayingCardsTests.swift
```
该模板在 `Sources/DeckOfPlayingcards` 提供了一个目录，用于存放以库的形式公开的单个模块，并提供了一个对应的目录用于存放测试。默认的包结构提供了一个由单个 target 组成的库，二者都与包同名，即 `DeckOfPlayingCards`；另外还有一个测试 target，你可以在开发代码的过程中向其中添加测试。
```swift
let package = Package(
    name: "DeckOfPlayingCards",
    products: [
        // Products define the executables and libraries a package produces, making them visible to other packages.
        .library(
            name: "DeckOfPlayingCards",
            targets: ["DeckOfPlayingCards"]
        ),
    ],
    targets: [
        // Targets are the basic building blocks of a package, defining a module or a test suite.
        // Targets can depend on other targets in this package and products from dependencies.
        .target(
            name: "DeckOfPlayingCards"
        ),
        .testTarget(
            name: "DeckOfPlayingCardsTests",
            dependencies: ["DeckOfPlayingCards"]
        ),
    ]
)
```
### 添加依赖

为了让本示例能够使用提供 PlayingCard 的库，需要添加对它的依赖。使用 `add-dependency` 命令，并提供该包的托管位置：
```bash
swift package add-dependency https://github.com/apple/example-package-playingcard --from 3.0.0
```
包中的每个依赖都会指定一个源 URL 和版本要求。源 URL 是当前用户可以访问的 URL，它指向一个 Git 仓库。包管理器使用遵循语义化版本（SemVer）约定的版本要求，来确定要检出哪个 Git 标签并用它来构建该依赖。

上面的示例使用参数 `--from 3.0.0` 来表示该依赖的版本要求。`from` 将所选依赖的版本限制为最低 `3.0.0`，最高可以到 git 仓库中可用的最新次版本和修订版本。包管理器使用标签并将其解释为语义化版本，以此确定可用的版本。该命令更新了 `Package.swift` 清单文件，添加了 `dependencies` 部分：
```swift
let package = Package(
    name: "DeckOfPlayingCards",
    products: [
        ...
    ],
    dependencies: [
        .package(url: "https://github.com/apple/example-package-playingcard", from: "3.0.0"),
    ],
    targets: [
        ...
    ]
)
```
添加依赖会使其对包可用，但默认情况下并不会将其包含到包中的 target 里。例如，如果你尝试使用 `swift build` 构建包，构建会成功，但会给出以下警告：
```bash
warning: 'deckofplayingcards': dependency 'example-package-playingcard' is not used by any target
```
如果你尝试在源代码中使用该库，例如 `import PlayingCard`，编译器会报告 `No such module 'PlayingCard'`。

当你运行 swift build 命令时，包管理器会下载所有依赖，编译它们，并根据 Package.swift 清单将它们链接到包模块。你可以在项目根目录的 `.build/checkouts` 目录中看到下载的源代码，在项目根目录的 `.build` 目录中看到中间构建产物。

你还需要在要使用该库的 target 上添加对它的依赖。使用 `add-target-dependency` 命令将该依赖添加到此包的 target 中。
```bash
swift package add-target-dependency PlayingCard DeckOfPlayingCards --package example-package-playingcard
```
这样 DeckOfPlayingCards 就可以通过 import 语句访问其所依赖模块的公共成员。上述命令会更新 `Package.swift` 清单，使 DeckOfPlayingCards target 现在引用该依赖：
```swift
.target(
    name: "DeckOfPlayingCards",
    dependencies: [
        .target(name: "PlayingCard"),
    ]
),
```
完成此更新后，运行 `swift build` 时，包的编译就不会再出现警告。

### 实现库

模板为包的源代码提供了一个空文件。删除其中的内容，添加 `import PlayingCard` 以及你的实现。以下代码提供了一个示例实现：
```swift
import PlayingCard

/// A model for shuffling and dealing a deck of playing cards.
///
/// The playing card deck consists of 52 individual cards in four suites: spades, hearts, diamonds, and clubs.
/// There are 13 ranks from two to ten, then jack, queen, king, and ace.
public struct Deck: Equatable {
  fileprivate var cards: [PlayingCard]

  /// Returns a deck of playing cards.
  public static func standard52CardDeck() -> Deck {
    var cards: [PlayingCard] = []
    for rank in Rank.allCases {
      for suit in Suit.allCases {
        cards.append(PlayingCard(rank: rank, suit: suit))
      }
    }

    return Deck(cards)
  }

  /// Creates a deck of playing cards.
  public init(_ cards: [PlayingCard]) {
    self.cards = cards
  }

  /// Randomly shuffles a deck of playing cards.
  public mutating func shuffle() {
    cards.shuffle()
  }

  /// Deals a card from the deck.
  ///
  /// The function returns the last card in the deck.
  public mutating func deal() -> PlayingCard? {
    guard !cards.isEmpty else { return nil }

    return cards.removeLast()
  }

  /// The number of remaining cards in the deck.
  public var count: Int {
    cards.count
  }
}

// MARK: - ExpressibleByArrayLiteral

extension Deck: ExpressibleByArrayLiteral {
  public init(arrayLiteral elements: PlayingCard...) {
    self.init(elements)
  }
}
```
使用 `swift build` 构建包，使用 `swift test` 运行与包关联的所有测试。默认模板还包含了默认使用 [swift-testing](https://swiftpackageindex.com/swiftlang/swift-testing/documentation/testing) 的结构，其中有一个空的但可以正常运行的测试：
```bash
[1/1] Planning build
Building for debugging...
[10/10] Linking DeckOfPlayingCardsPackageTests
Build complete! (2.68s)
Test Suite 'All tests' started at 2025-10-09 13:12:08.094.
Test Suite 'All tests' passed at 2025-10-09 13:12:08.095.
     Executed 0 tests, with 0 failures (0 unexpected) in 0.000 (0.001) seconds
◇ Test run started.
↳ Testing Library Version: 1400
↳ Target Platform: arm64e-apple-macos14.0
◇ Test example() started.
✔ Test example() passed after 0.001 seconds.
✔ Test run with 1 test in 0 suites passed after 0.001 seconds.
```
### 为包添加测试

扩展测试，让它们使用库中的代码。更新 `Tests/DeckOfPlayingCardsTests/DeckOfPlayingCardsTests.swift` 的内容：
```swift
import DeckOfPlayingCards
import PlayingCard
import Testing

struct DeckTests {
  @Test
  func standard52CardDeck() {
    var countByPlayingCard: [PlayingCard: Int] = [:]

    var deck = Deck.standard52CardDeck()
    while let playingCard = deck.deal() {
      countByPlayingCard[playingCard, default: 0] += 1
    }

    #expect(countByPlayingCard.count == 52)
    #expect(countByPlayingCard.values.allSatisfy({ $0 == 1 }))

    for rank in Rank.allCases {
      for suit in Suit.allCases {
        let playingCard = PlayingCard(rank: rank, suit: suit)
        #expect(countByPlayingCard[playingCard] == 1)
      }
    }
  }

  @Test
  func deal() {
    let playingCard = PlayingCard(rank: .ace, suit: .clubs)
    var deck: Deck = [playingCard]

    #expect(deck.deal() == playingCard)
    #expect(deck.deal() == nil)
  }

  @Test
  func countEmptyDeckHasZeroCards() {
    let deck = Deck()
    //XCTAssertEqual(deck.count, 0)
    #expect(deck.count == 0)
  }

  @Test
  func countStandard52CardDeckHas52Cards() {
    let deck = Deck.standard52CardDeck()

    #expect(deck.count == 52)
  }

  @Test
  func countDealingDecreasesCountByOne() throws {
    var deck = Deck([
      PlayingCard(rank: .ace, suit: .spades), PlayingCard(rank: .queen, suit: .hearts),
    ])

    #expect(deck.count == 2)
    try #require(deck.deal() != nil)
    #expect(deck.count == 1)
  }
}
```
然后再次运行测试时，你会看到每个测试及其结果：
```bash
Building for debugging...
[6/6] Linking DeckOfPlayingCardsPackageTests
Build complete! (0.44s)
Test Suite 'All tests' started at 2025-10-09 13:16:44.052.
Test Suite 'All tests' passed at 2025-10-09 13:16:44.052.
     Executed 0 tests, with 0 failures (0 unexpected) in 0.000 (0.001) seconds
◇ Test run started.
↳ Testing Library Version: 1400
↳ Target Platform: arm64e-apple-macos14.0
◇ Suite DeckTests started.
◇ Test deal() started.
◇ Test countStandard52CardDeckHas52Cards() started.
◇ Test countEmptyDeckHasZeroCards() started.
◇ Test standard52CardDeck() started.
◇ Test countDealingDecreasesCountByOne() started.
✔ Test countDealingDecreasesCountByOne() passed after 0.001 seconds.
✔ Test deal() passed after 0.001 seconds.
✔ Test countStandard52CardDeckHas52Cards() passed after 0.001 seconds.
✔ Test countEmptyDeckHasZeroCards() passed after 0.001 seconds.
✔ Test standard52CardDeck() passed after 0.001 seconds.
✔ Suite DeckTests passed after 0.001 seconds.
✔ Test run with 5 tests in 1 suite passed after 0.001 seconds.
```
> DeckOfPlayingCards 示例包的完整代码可以在 [https://github.com/apple/example-package-deckofplayingcards](https://github.com/apple/example-package-deckofplayingcards) 找到。

### 共享你的包

你可以在本地的其他 Swift 包中使用这个包，也可以通过 git 托管服务商共享这个包。当你想发布自己的包时，请创建一个与语义化版本的主版本、次版本和修订版本相匹配的 git 标签，并将该标签推送到你的 git 托管服务商。例如，要为包标记语义化版本 `0.1`（表示这是最初的次版本发布），请使用标签 `0.1.0`。

关于共享包的更多信息，请参阅[发布 Swift 包](https://docs.swiftgg.team/latest/documentation/packagemanagerdocs/releasingpublishingapackage)。

### 解析传递依赖

包管理器会解析你所使用的包的依赖及其所有传递依赖。另一个示例包 `Dealer` 以本指南创建的包为例，说明了其工作原理。你可以在 [https://github.com/swiftlang/example-package-dealer/](https://github.com/swiftlang/example-package-dealer/) 在线浏览该示例包，也可以将其下载到本地进行探索：
```bash
git clone https://github.com/swiftlang/example-package-dealer.git
cd example-package-dealer
```
dealer 包还额外依赖了 [Swift Argument Parser](https://github.com/apple/swift-argument-parser)，这是一个帮助命令行应用程序解析参数的包。


要查看包的解析过程和所做的选择，请运行 `swift package resolve` 命令。
```bash
Fetching https://github.com/swiftlang/example-package-deckofplayingcards.git
Fetching https://github.com/apple/swift-argument-parser.git from cache
Fetched https://github.com/swiftlang/example-package-deckofplayingcards.git from cache (0.41s)
Fetched https://github.com/apple/swift-argument-parser.git from cache (0.58s)
Computing version for https://github.com/swiftlang/example-package-deckofplayingcards.git
Computed https://github.com/swiftlang/example-package-deckofplayingcards.git at 4.0.0 (0.94s)
Fetching https://github.com/apple/example-package-playingcard.git from cache
Fetched https://github.com/apple/example-package-playingcard.git from cache (0.30s)
Computing version for https://github.com/apple/example-package-playingcard.git
Computed https://github.com/apple/example-package-playingcard.git at 4.0.0 (0.66s)
Computing version for https://github.com/apple/swift-argument-parser.git
Computed https://github.com/apple/swift-argument-parser.git at 1.6.1 (0.39s)
Creating working copy for https://github.com/apple/swift-argument-parser.git
Working copy of https://github.com/apple/swift-argument-parser.git resolved at 1.6.1
Creating working copy for https://github.com/apple/example-package-playingcard.git
Working copy of https://github.com/apple/example-package-playingcard.git resolved at 4.0.0
Creating working copy for https://github.com/swiftlang/example-package-deckofplayingcards.git
Working copy of https://github.com/swiftlang/example-package-deckofplayingcards.git resolved at 4.0.0
```
当你运行 `swift build` 或 `swift test` 时，这个过程会自动进行，从而让依赖可供你的项目使用。与前面的包一样，你可以使用 `swift build` 构建这个包，并使用 `swift test` 命令运行包的测试并查看结果。

由于 dealer 包提供了一个命令行可执行文件，你还可以使用 `swift run` 运行该包构建出的可执行文件：
```bash
[1/1] Planning build
Building for debugging...
[1/1] Write swift-version-2C315BDEC41BFF30.txt
Build of product 'dealer' complete! (0.13s)
Error: Missing expected argument '<count> ...'

OVERVIEW: Shuffles a deck of playing cards and deals a number of cards.

For each count argument, prints a line of tab-delimited cards to stdout,
or if there aren't enough cards remaining,
prints "Not enough cards" to stderr and exits with a nonzero status.

USAGE: dealer <count> ...

ARGUMENTS:
  <count>                 The number of cards to deal at a time.

OPTIONS:
  -h, --help              Show help information.
```
指定可执行文件的名称以及所需的参数来试用它，例如 `swift run dealer 5`：
```bash
Building for debugging...
[1/1] Write swift-version-2C315BDEC41BFF30.txt
Build of product 'dealer' complete! (0.07s)
♢ J    ♢ 3    ♢ 7    ♣︎ 5    ♡ 7
```
默认情况下，包的构建产物也位于 `.build` 目录中，你也可以在那里直接执行该工具。例如，dealer 包的调试构建（默认）位于 `.build/debug/dealer`。你可以在终端中调用它：`.build/debug/dealer 5`
```bash
♠︎ 6    ♡ 4    ♣︎ 4    ♡ A    ♡ K
```