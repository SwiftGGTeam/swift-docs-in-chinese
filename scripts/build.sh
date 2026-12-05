#!/bin/bash
# 构建全部中文 DocC 文档，并合并成一个可静态托管的站点。
# 用法：scripts/build.sh [输出目录，默认 _site]
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-_site}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"; rm -f PackageManagerDocs.docc/header.html MigrationGuide.docc/header.html PackageManagerDocs.docc/footer.html MigrationGuide.docc/footer.html' EXIT

# 注意：模块名和 Info.plist 中的 CFBundleDisplayName 决定 URL 路径，必须保持英文，
# 与 docs.swift.org 的路径一致；中文标题写在各文档根页面的 @DisplayName / 一级标题里。
build() { # <catalog> <模块名> <bundle id>
  cp templates/header.html "$1/header.html"
  cp templates/footer.html "$1/footer.html"
  local symbols=()
  # SwiftPM 文档的根页面是空模块 ``PackageManagerDocs``，上游构建时有它的符号图；这里提供一个空的符号图
  [ -d "symbols/$2" ] && symbols=(--additional-symbol-graph-dir "symbols/$2")
  xcrun docc convert "$1" ${symbols[@]+"${symbols[@]}"} \
    --experimental-enable-custom-templates \
    --fallback-display-name "$2" \
    --fallback-bundle-identifier "$3" \
    --transform-for-static-hosting \
    --output-path "$WORK/$(basename "$1" .docc).doccarchive"
}

build PackageManagerDocs.docc PackageManagerDocs org.swift.swiftpm
build MigrationGuide.docc MigrationGuide org.swift.migration.6

rm -rf "$OUT"
xcrun docc merge "$WORK"/*.doccarchive \
  --synthesized-landing-page-name "Swift 文档" \
  --synthesized-landing-page-kind "文档" \
  --output-path "$OUT"

# 首页的分组与顺序和 docs.swift.org 保持一致（见 hub.json）
python3 scripts/hub.py "$OUT"

# 根路径跳转到文档首页
cat > "$OUT/index.html" <<'HTML'
<!DOCTYPE html>
<html lang="zh-Hans">
<head>
  <meta charset="utf-8">
  <meta http-equiv="refresh" content="0;url=/documentation/">
  <link rel="canonical" href="/documentation/">
  <title>Swift 中文文档</title>
</head>
<body><p>正在跳转到<a href="/documentation/">文档首页</a>……</p></body>
</html>
HTML
[ -f CNAME ] && cp CNAME "$OUT/CNAME"
echo "已生成：$OUT"
