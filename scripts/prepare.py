#!/usr/bin/env python3
"""把中文化配置（zh.json、translations/、overrides/）应用到 swiftlang/docs 的检出目录上。

用法：python3 scripts/prepare.py <swiftlang/docs 检出目录>

- translations/<source-id>/ 下的内容覆盖到该文档来源的检出目录中
  （其中的每个 .docc 目录整体替换上游的同名目录）。
  local 类型的来源直接覆盖；git 类型的来源在构建前的 preflight 中覆盖。
- overrides/common/ 覆盖上游的 common/（页眉、页脚模板）。
- zh.json 中的 source_overrides 修改 sources.json 中的来源（例如 TSPL 改用中文版仓库）。
- zh.json 中的 navigation 把侧边栏的分组名、条目名译为中文。
"""
import json, os, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
docs = Path(sys.argv[1]).resolve()
zh = json.loads((ROOT / "zh.json").read_text(encoding="utf-8"))
scripts = docs / "scripts"


def overlay(src: Path, dst: Path):
    """把 src 下的内容复制到 dst；.docc 目录整体替换。"""
    for item in src.iterdir():
        target = dst / item.name
        if item.is_dir() and item.suffix == ".docc":
            shutil.rmtree(target, ignore_errors=True)
            shutil.copytree(item, target)
        elif item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
            overlay(item, target)
        else:
            shutil.copy2(item, target)


# 供 git 来源在 preflight 中调用
if len(sys.argv) == 4 and sys.argv[2] == "--overlay":
    overlay(ROOT / "translations" / sys.argv[3], Path.cwd())
    print(f"已覆盖中文翻译：{sys.argv[3]}")
    sys.exit(0)

# ---- sources.json ----
sources_file = scripts / "sources.json"
sources = json.loads(sources_file.read_text(encoding="utf-8"))
sources["canonical_base_url"] = zh["canonical_base_url"]
by_id = {s["id"]: s for s in sources["sources"]}
for sid, changes in zh.get("source_overrides", {}).items():
    for k, v in changes.items():
        if v is None:
            by_id[sid].pop(k, None)
        else:
            by_id[sid][k] = v

for tdir in sorted((ROOT / "translations").iterdir()):
    sid = tdir.name
    if sid not in by_id:
        sys.exit(f"translations/{sid} 对应的来源不在 sources.json 中")
    src = by_id[sid]
    if src["type"] == "local":
        overlay(tdir, docs / src["path"])
        print(f"已覆盖中文翻译：{sid}")
    elif src["type"] == "git":
        cmd = f'python3 "{ROOT / "scripts" / "prepare.py"}" "{docs}" --overlay {sid}'
        src["preflight"] = f'{src["preflight"]} && {cmd}' if src.get("preflight") else cmd
    else:
        sys.exit(f"{sid} 是 {src['type']} 类型，不支持覆盖翻译")
sources_file.write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---- navigation.json ----
nav_file = scripts / "navigation.json"
nav = json.loads(nav_file.read_text(encoding="utf-8"))
tr = zh["navigation"]
for group in nav["groups"]:
    if group.get("title"):
        group["title"] = tr["groups"].get(group["title"], group["title"])
    for m in group.get("modules", []):
        if "url" in m and m["url"] in tr["links"]:
            m.update(tr["links"][m["url"]])
        elif m.get("path") in tr["titles"]:
            m["title"] = tr["titles"][m["path"]]
nav_file.write_text(json.dumps(nav, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# ---- 首页标题 ----
build = scripts / "build_docs.py"
text = build.read_text(encoding="utf-8")
old = 'landing_page_name="Swift Documentation"'
if old not in text:
    sys.exit("build_docs.py 中找不到首页标题，上游可能改了实现")
build.write_text(text.replace(old, f'landing_page_name="{zh["landing_page_name"]}"'), encoding="utf-8")

# ---- 页眉、页脚 ----
overlay(ROOT / "overrides" / "common", docs / "common")
print("中文化配置已应用")
