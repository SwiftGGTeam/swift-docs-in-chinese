# 添加 shell 自动补全

为 swiftly 生成 shell 自动补全。

## 概述

Swiftly 可以为你的 shell 生成自动补全脚本，用于自动补全子命令、参数、选项和标志。这一功能借助 [swift-argument-parser](https://apple.github.io/swift-argument-parser/documentation/argumentparser/installingcompletionscripts/) 实现，它支持 Bash、Z shell 和 Fish。

你可以使用隐藏的 `--generate-completion-script` 标志并指定 shell 类型，让 swiftly 生成脚本，如下所示：

```
swiftly --generate-completion-script <shell>
```

@TabNavigator {
    @Tab("zsh") {
        如果你安装了 [oh-my-zsh](https://ohmyz.sh/)，这条命令会把 swiftly 的补全脚本安装到默认目录中：

        ```
        swiftly --generate-completion-script zsh > ~/.oh-my-zsh/completions/_swiftly
        ```

        否则，你需要将补全脚本所在的路径添加到函数路径中，并开启补全脚本的自动加载。首先，将以下几行添加到 ~/.zshrc：

        ```
        fpath=(~/.zsh/completions $fpath)
        autoload -U compinit
        compinit
        ```

        然后，创建补全目录，并将 swiftly 的补全脚本添加到其中：

        ```
        mkdir -p ~/.zsh/completions && swiftly --generate-completion-script zsh > ~/.zsh/completions/_swiftly
        ```
    }

    @Tab("bash") {
        如果你安装了 [bash-completion](https://github.com/scop/bash-completion)，这条命令会把 swiftly 的补全脚本安装到默认目录中：

        ```
        swiftly --generate-completion-script bash > swiftly.bash
        # copy swiftly.bash to /usr/local/etc/bash_completion.d
        ```

        如果没有安装 bash-completion，请为补全脚本创建一个目录，并在其中生成脚本：

        ```
        mkdir -p ~/.bash_completions && swiftly --generate-completion-script bash > ~/.bash_completions/swiftly.bash
        ```

        在你的 `~/.bash_profile` 或 `~/.bashrc` 文件中添加一行，用于加载（source）该脚本：

        ```
        source ~/.bash_completions/swiftly.bash
        ```
    }

    @Tab("fish") {
        将补全脚本生成到环境变量 `$fish_completion_path` 中的任一路径下。通常，这条命令会把脚本生成到正确的位置：

        ```
        swiftly --generate-completion-script fish > ~/.config/fish/completions/swiftly.fish
        ```
    }
}

安装补全脚本后，你可以输入 swiftly 命令，然后按下特殊按键（例如 Tab 键），shell 就会显示可用的子命令、参数或选项，让你更轻松地拼出一条可用的命令行。
