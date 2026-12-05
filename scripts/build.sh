#!/bin/bash
# 用 swiftlang/docs（docs.swift.org 的构建流程）构建整个文档站点，已翻译的文档替换为中文版。
# 用法：scripts/build.sh [输出目录]   默认输出到 _site
# 需要 Swift 6.4 工具链、git 和 python3；CI 中在 swift:6.4 容器里运行。
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"
OUT="$(mkdir -p "${1:-_site}" && cd "${1:-_site}" && pwd)"
WORK="${WORK:-$ROOT/.work}"
REPO=$(python3 -c 'import json;print(json.load(open("zh.json"))["upstream"]["repo"])')
REF=$(python3 -c 'import json;print(json.load(open("zh.json"))["upstream"]["ref"])')

rm -rf "$WORK/docs"
mkdir -p "$WORK"
git clone -q --depth 1 --branch "$REF" "$REPO" "$WORK/docs"
echo "swiftlang/docs $REF @ $(git -C "$WORK/docs" rev-parse --short HEAD)"

python3 scripts/prepare.py "$WORK/docs"
python3 "$WORK/docs/scripts/build_docs.py" --output-dir "$OUT" --workspace "$WORK/workspace"

# 站点根目录：跳转到文档首页；旧地址 /documentation/... 跳转到 /latest/documentation/...
cat > "$OUT/index.html" <<'HTML'
<!DOCTYPE html>
<meta charset="utf-8">
<title>Swift 文档</title>
<meta http-equiv="refresh" content="0; url=/latest/documentation/">
<link rel="canonical" href="https://docs.swiftgg.team/latest/documentation/">
HTML
cat > "$OUT/404.html" <<'HTML'
<!DOCTYPE html>
<meta charset="utf-8">
<title>页面未找到</title>
<script>
  var p = location.pathname;
  if (/^\/(documentation|tutorials|data|index)\//.test(p)) location.replace("/latest" + p + location.search + location.hash);
  else location.replace("/latest/documentation/");
</script>
HTML
cp CNAME "$OUT/CNAME"
echo "已生成：$OUT"
