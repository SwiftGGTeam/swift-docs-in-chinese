#!/usr/bin/env python3
"""按 hub.json 改写合并后站点的首页（data/documentation.json）和侧边栏（index/index.json），
使其与 docs.swift.org/latest/documentation/ 一致。
用法：python3 scripts/hub.py <站点目录>"""
import json, sys, os

site = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hub = json.load(open(os.path.join(root, "hub.json"), encoding="utf-8"))

def load(rel):
    return json.load(open(os.path.join(site, rel), encoding="utf-8"))

def save(rel, data):
    json.dump(data, open(os.path.join(site, rel), "w", encoding="utf-8"), ensure_ascii=False)

# ---- 首页 ----
doc = load("data/documentation.json")
refs = doc["references"]
sections = []
for sec in hub["sections"]:
    ids = []
    for item in sec["items"]:
        if item.get("navOnly"):
            continue
        if "local" in item:
            if item["local"] not in refs:
                sys.exit(f"hub.json 中的 {item['local']} 不在合并结果里")
            ids.append(item["local"])
            continue
        url = item["url"]
        # 与本站文档一样以「合集」形式显示（带图标），链接指向外部地址
        refs[url] = {
            "type": "topic", "kind": "symbol", "role": "collection",
            "identifier": url, "url": url, "title": item["title"],
            "abstract": [{"type": "text", "text": item.get("abstract", "")}],
        }
        ids.append(url)
    s = {"identifiers": ids}
    if sec.get("title"):
        s["title"] = sec["title"]
    sections.append(s)
doc["topicSections"] = sections
doc.pop("topicSectionsStyle", None)  # 与 docs.swift.org 一样使用列表样式
doc["metadata"]["title"] = hub["title"]
doc["metadata"]["roleHeading"] = ""
save("data/documentation.json", doc)

# ---- 侧边栏 ----
index = load("index/index.json")
top = index["interfaceLanguages"]["swift"][0]
local = {}
for child in top.get("children", []):
    local[child["path"].lower()] = child
children = []
for sec in hub["sections"]:
    if sec.get("title"):
        children.append({"type": "groupMarker", "title": sec["title"]})
    for item in sec["items"]:
        if "local" in item:
            path = "/documentation/" + item["local"].rsplit("/", 1)[1].lower()
            node = local.get(path)
            if node is None:
                sys.exit(f"侧边栏中找不到 {path}")
            children.append(node)
        else:
            children.append({"type": "resources", "title": item.get("nav", item.get("title")),
                             "path": item["url"], "external": True})
top["children"] = children
top["title"] = hub["title"]
save("index/index.json", index)

print(f"首页 {sum(len(s['identifiers']) for s in sections)} 项，侧边栏 {len(children)} 项")
