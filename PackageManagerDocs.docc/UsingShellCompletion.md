# 使用 shell 补全脚本

自定义你的 shell，让它自动补全 swift package 命令。

## 概述

包管理器自带适用于 Bash、Zsh 和 Fish 的补全脚本。要使用补全功能，请为你的 shell 生成补全列表。

### Bash

使用以下命令将 Bash 补全安装到 `~/.swift-package-complete.bash`，并通过 `~/.bash_profile` 文件自动加载它们。

```bash
swift package completion-tool generate-bash-script > ~/.swift-package-complete.bash
echo -e "source ~/.swift-package-complete.bash\n" >> ~/.bash_profile
source ~/.swift-package-complete.bash
```

或者，将以下命令添加到 `~/.bash_profile` 文件中，直接加载补全：

```bash
# Source Swift completion
if [ -n "`which swift`" ]; then
    eval "`swift package completion-tool generate-bash-script`"
fi
```

### Zsh

使用以下命令将 Zsh 补全安装到 `~/.zsh/_swift`。你可以选择其他文件夹，但文件名必须是 `_swift`。这些命令还会通过 `~/.zshrc` 文件将 `~/.zsh` 添加到你的 `$fpath` 中。

```bash
mkdir ~/.zsh
swift package completion-tool generate-zsh-script > ~/.zsh/_swift
echo -e "fpath=(~/.zsh \$fpath)\n" >> ~/.zshrc
compinit
```
