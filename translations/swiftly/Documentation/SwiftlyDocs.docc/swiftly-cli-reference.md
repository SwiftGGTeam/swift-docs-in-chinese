# swiftly

<!-- THIS FILE HAS BEEN GENERATED using the following command: swift package plugin generate-docs-reference -->

## 概述

用于安装和管理 Swift 工具链的实用工具。

```
swiftly [--version] [--help]
```

**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*


## install

安装一个新的工具链。

```
swiftly install [<version>] [--use] [--verify] [--no-verify] [--post-install-file=<post-install-file>] [--progress-file=<progress-file>] [--format=<format>] [--assume-yes] [--verbose] [--version] [--help]
```

**version:**

*要安装的工具链版本。*


可以提供字符串「latest」来安装最新的稳定发布版本：

    $ swiftly install latest

可以通过提供完整的工具链名称来安装特定的工具链，例如带修订版本号的稳定发布版本（如 a.b.c）：

    $ swiftly install 5.4.2

或者带日期的快照：

    $ swiftly install 5.7-snapshot-2022-06-20
    $ swiftly install main-snapshot-2022-06-20

省略修订版本号，可以安装特定次版本的最新修订发布版本：

    $ swiftly install 5.6

同样，省略日期，可以安装与给定开发分支关联的最新快照：

    $ swiftly install 5.7-snapshot
    $ swiftly install main-snapshot

安装当前选中的工具链，例如 .swift-version 文件中指定的工具链：

    $ swiftly install

注意：Swiftly 会将工具链下载到一个临时文件中，并在安装过程中随后将其清理。如果这些文件对于系统临时目录来说过大，可以通过设置 `TMPDIR` 环境变量来指定其他位置。

    $ TMPDIR=/large/file/tmp/storage swiftly install latest


**--use:**

*将新安装的工具链标记为正在使用。*


**--verify:**

*在继续安装之前，是否验证工具链的 PGP 签名。*


**--no-verify:**

*在继续安装之前，是否验证工具链的 PGP 签名。*


**--post-install-file=\<post-install-file\>:**

*安装后脚本的文件路径*

如果所安装的工具链有额外的安装后步骤，这些步骤会以命令的形式写入此文件，可以在安装完成后运行。


**--progress-file=\<progress-file\>:**

*以 JSONL 格式写入进度信息的文件路径*

进度信息会以 JSON 对象的形式追加到此文件中，每行一个。每条进度记录包含时间戳、进度百分比和一条描述性消息。该文件必须可写，否则会抛出错误。


**--format=\<format\>:**

*输出格式（text、json）*


**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## list-available

列出可供安装的工具链。

```
swiftly list-available [<toolchain-selector>] [--format=<format>] [--version] [--help]
```

**toolchain-selector:**

*列出工具链时使用的过滤条件。*


工具链选择器决定要列出哪些工具链。如果没有提供选择器，则会列出所有可用的发布版本工具链：

    $ swiftly list-available

将主版本指定为选择器，可以列出与给定主版本关联的可用工具链：

    $ swiftly list-available 5

同样，将次版本指定为选择器，可以列出与给定次版本关联的可用工具链：

    $ swiftly list-available 5.2

将分支指定为选择器，可以列出给定开发分支的已安装快照：

    $ swiftly list-available main-snapshot
    $ swiftly list-available x.y-snapshot

请注意，不支持列出早于最新发布版本（主版本号和次版本号）的可用快照。


**--format=\<format\>:**

*输出格式（text、json）*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## use

设置正在使用的工具链或默认工具链。如果没有提供工具链，则打印当前正在使用的工具链（如果有的话）。

```
swiftly use [--print-location] [--global-default] [--format=<format>] [--assume-yes] [--verbose] [<toolchain>] [--version] [--help]
```

**--print-location:**

*打印正在使用的工具链的位置。仅在没有提供工具链参数时有效。*


**--global-default:**

*设置在没有 .swift-version 文件时使用的全局默认工具链。*


**--format=\<format\>:**

*输出格式（text、json）*


**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**toolchain:**

*要使用的工具链。*


如果没有提供工具链，则会打印当前正在使用的工具链（如果有的话）。这取决于当前工作目录以及存在的 `.swift-version` 文件。如果正在使用的工具链同时也是全局默认工具链，则会将其显示为默认工具链。

    $ swiftly use

可以提供字符串「latest」来使用最新的稳定发布版本：

    $ swiftly use latest

可以通过提供完整的工具链名称来选择特定的工具链，例如带修订版本号的稳定发布版本（如 a.b.c）：

    $ swiftly use 5.4.2

或者带日期的快照：

    $ swiftly use 5.7-snapshot-2022-06-20
    $ swiftly use main-snapshot-2022-06-20

省略修订版本号，可以使用特定次版本的最新修订发布版本：

    $ swiftly use 5.6

同样，省略日期，可以使用与给定开发分支关联的最新快照：

    $ swiftly use 5.7-snapshot
    $ swiftly use main-snapshot

仅限 macOS：有一个特殊的选择器可以让 swiftly 使用你的 Xcode 工具链。如果安装了多个版本的 Xcode，swiftly 会使用 xcode-select 当前选中的工具链。

    $ swiftly use xcode


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## uninstall

移除已安装的工具链。

```
swiftly uninstall <toolchains>... [--assume-yes] [--verbose] [--version] [--help]
```

**toolchains:**

*要卸载的一个或多个工具链。*


工具链选择器列表决定要卸载哪些工具链。将完整名称用作选择器，可以卸载特定的工具链，例如带修订版本号的完整稳定发布版本（a.b.c）：

    $ swiftly uninstall 5.2.1

或者带日期的完整快照名称（a.b-snapshot-YYYY-mm-dd）：

    $ swiftly uninstall 5.7-snapshot-2022-06-20

使用多个工具链选择器，可以一次卸载多个工具链：

    $ swiftly uninstall 5.2.1 6.0.1

使用不那么具体的选择器，也可以一次卸载多个工具链。例如，可以省略修订版本号，卸载与给定次版本关联的所有工具链：

    $ swiftly uninstall 5.6

类似地，省略日期，可以卸载与给定分支关联的所有快照工具链：

    $ swiftly uninstall main-snapshot
    $ swiftly uninstall 5.7-snapshot

指定「latest」，可以卸载最新安装的稳定发布版本：

    $ swiftly uninstall latest

最后，指定「all」，可以卸载所有已安装的工具链：

    $ swiftly uninstall all


**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## list

列出已安装的工具链。

```
swiftly list [<toolchain-selector>] [--format=<format>] [--version] [--help]
```

**toolchain-selector:**

*列出工具链时使用的过滤条件。*


工具链选择器决定要列出哪些工具链。如果没有提供选择器，则会列出所有已安装的工具链：

    $ swiftly list

将主版本指定为选择器，可以列出与给定主版本关联的已安装工具链：

    $ swiftly list 5

同样，将次版本指定为选择器，可以列出与给定次版本关联的已安装工具链：

    $ swiftly list 5.2

将分支指定为选择器，可以列出给定开发分支的已安装快照：

    $ swiftly list main-snapshot
    $ swiftly list 5.7-snapshot


**--format=\<format\>:**

*输出格式（text、json）*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## update

将已安装的工具链更新到较新的版本。

```
swiftly update [<toolchain>] [--assume-yes] [--verbose] [--verify] [--no-verify] [--post-install-file=<post-install-file>] [--version] [--help]
```

**toolchain:**

*要更新的已安装工具链。*


更新工具链包括卸载该工具链，并安装一个比它更新的新工具链。

如果没有为 update 命令提供参数，则会更新当前正在使用的工具链。如果该工具链是稳定发布版本，它会被更新到该 major.minor 版本的最新修订版本。如果当前正在使用的工具链是快照，则会被更新到该开发分支的最新快照。

    $ swiftly update

可以提供字符串「latest」，将已安装的版本最新的稳定发布版本工具链更新到最新可用的稳定发布版本。这可能会将工具链更新到更高的主版本、次版本或修订版本。

    $ swiftly update latest

指定完整的版本号，可以将特定的稳定发布版本更新到该版本的最新修订版本：

    $ swiftly update 5.6.0

在指定的版本中省略修订版本号，会将所提供次版本下最新安装的工具链更新到该次版本最新可用的发布版本。例如，下面的命令会将最新安装的 Swift 5.4 发布版本工具链更新到最新可用的 Swift 5.4 发布版本：

    $ swiftly update 5.4

类似地，在指定的版本中省略次版本号，会将所提供主版本下最新安装的工具链更新到该主版本最新可用的发布版本。请注意，这可能会将工具链更新到更高的次版本。

    $ swiftly update 5

只指定分支，可以将给定开发分支的最新快照工具链更新到该分支最新可用的快照：

    $ swiftly update 5.7-snapshot
    $ swiftly update main-snapshot

包含日期，可以更新特定的快照工具链：

    $ swiftly update 5.9-snapshot-2023-09-20
    $ swiftly update main-snapshot-2023-09-20


**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--verify:**

*在继续安装之前，是否验证工具链的 PGP 签名。*


**--no-verify:**

*在继续安装之前，是否验证工具链的 PGP 签名。*


**--post-install-file=\<post-install-file\>:**

*安装后脚本的文件路径*

如果所安装的工具链有额外的安装后步骤，这些步骤会以命令的形式写入此文件，可以在安装完成后运行。


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## init

在你的用户账户中执行 swiftly 初始化。

```
swiftly init [--no-modify-profile] [--overwrite] [--platform=<platform>] [--skip-install] [--quiet-shell-followup] [--assume-yes] [--verbose] [--version] [--help]
```

**--no-modify-profile:**

*不尝试修改 profile 文件来在登录时设置环境变量（例如 PATH）。*


**--overwrite:**

*覆盖在所配置的 SWIFTLY_HOME 中找到的现有 swiftly 安装（如果有的话）。如果未指定此选项且找到了现有安装，则会更新 swiftly 可执行文件，但不会修改安装的其余部分。*


**--platform=\<platform\>:**

*为 swiftly 指定当前的 Linux 平台*


**--skip-install:**

*跳过安装最新的工具链*


**--quiet-shell-followup:**

*不输出后续 shell 命令提示*


**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## self-update

更新 swiftly 自身的版本。

```
swiftly self-update [--assume-yes] [--verbose]  [--version] [--help]
```

**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## run

运行命令，并将其中的工具链命令代理到所选的工具链。

```
swiftly run <command>... [--version] [--help]
```

**command:**

*运行命令，并将其中的工具链命令代理到所选的工具链。*


使用所选的工具链运行命令。该工具链的命令会成为系统路径中的默认命令。

你可以直接运行一个常用的工具链命令：

    $ swiftly run swift build

也可以运行另一个会调用一个或多个工具链命令的程序（或脚本）：

    $ CC=clang swiftly run make  # Builds targets using clang
    $ swiftly run ./build-things.sh  # Script invokes 'swift build' to create certain product binaries

工具链的选择由 Swift 版本文件 `.swift-version` 决定，并以全局默认工具链作为后备。更多细节请参阅 `swiftly use` 命令。

你也可以使用一种特殊语法，在命令执行期间临时覆盖选择机制。以「+」为前缀的参数会被视为选择器。

    $ swiftly run swift build +latest
    $ swiftly run swift build +5.10.1

第一条命令使用最新的工具链构建 Swift 包，第二条命令选择 5.10.1 工具链。请注意，如果这些工具链尚未安装，run 会失败并给出错误消息。你可以使用 `swiftly install <toolchain>` 预先安装工具链，以确保成功。

如果你运行的命令需要带有「+」前缀的参数，可以通过双写为「++」来对其转义。

    $ swiftly run ./myscript.sh ++abcde

脚本接收到的参数是「+abcde」。如果有多个带「+」前缀的参数需要转义，你可以使用一个「++」参数来禁用选择，它会关闭对后续参数的所有选择器参数处理。这类似于许多参数解析器中用来关闭对后续参数的标志和选项处理的「--」。

    $ swiftly run ./myscript.sh ++ +abcde +xyz

脚本会先接收到参数「+abcde」，然后是「+xyz」。


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## self-uninstall

卸载 swiftly 自身。

```
swiftly self-uninstall [--assume-yes] [--verbose] [--version] [--help]
```

**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## link

链接 swiftly，使其恢复对活动工具链的管理。

```
swiftly link [<toolchain-selector>] [--assume-yes] [--verbose] [--version] [--help]
```

**toolchain-selector:**

*如果 swiftly 已被禁用，则重新链接它。*


如果 swiftly 已被禁用，则重新链接它。


**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## unlink

取消链接 swiftly，使其不再管理活动工具链。

```
swiftly unlink [<toolchain-selector>] [--assume-yes] [--verbose] [--version] [--help]
```

**toolchain-selector:**

*取消链接 swiftly，从而允许使用系统默认工具链。*


取消链接 swiftly，直到使用以下命令再次链接 swiftly：

    $ swiftly link


**--assume-yes:**

*假定回答「yes」，从而禁用确认提示*


**--verbose:**

*启用 swiftly 的详细输出*


**--version:**

*显示版本。*


**--help:**

*显示帮助信息。*




## help

显示子命令的帮助信息。

```
swiftly help [<subcommands>...]  [--version]
```

**subcommands:**


**--version:**

*显示版本。*




