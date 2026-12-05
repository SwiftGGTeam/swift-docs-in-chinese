#!/usr/bin/env python3
"""按 hub.json 改写合并后站点的首页 data/documentation.json，
使分组与顺序和 docs.swift.org/latest/documentation/ 一致。
用法：python3 scripts/hub.py <站点目录>"""
import json, sys, os

site = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hub = json.load(open(os.path.join(root, "hub.json"), encoding="utf-8"))
path = os.path.join(site, "data", "documentation.json")
doc = json.load(open(path, encoding="utf-8"))

refs = doc["references"]
sections = []
for sec in hub["sections"]:
    ids = []
    for item in sec["items"]:
        if "local" in item:
            if item["local"] not in refs:
                sys.exit(f"hub.json 中的 {item['local']} 不在合并结果里")
            ids.append(item["local"])
            continue
        url = item["url"]
        refs[url] = {
            "type": "link",
            "identifier": url,
            "url": url,
            "title": item["title"],
            "titleInlineContent": [{"type": "text", "text": item["title"]}],
            "abstract": [{"type": "text", "text": item.get("abstract", "")}],
        }
        ids.append(url)
    s = {"identifiers": ids}
    if sec.get("title"):
        s["title"] = sec["title"]
    sections.append(s)

doc["topicSections"] = sections
doc.pop("topicSectionsStyle", None)   # 与 docs.swift.org 一样使用列表样式
doc["metadata"]["title"] = hub["title"]
doc["metadata"]["roleHeading"] = ""
json.dump(doc, open(path, "w", encoding="utf-8"), ensure_ascii=False)
print(f"首页已按 hub.json 生成：{sum(len(s['identifiers']) for s in sections)} 项")
