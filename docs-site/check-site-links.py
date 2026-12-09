#!/usr/bin/env python3
"""docs/ の文書が、このサイトの URL で書いたリンクの行き先を確かめる。

集約リポジトリの文書は、IF の文書と Swagger UI へ、このサイトの URL でリンクしている。
Zensical が確かめるのは相対リンクだけなので、URL で書いたリンクは、ビルドしたサイト（site/）と照らして確かめる。
行き先のページか見出しが無ければ、一覧を出して終了コード 1 を返す。

使い方: check-site-links.py <サイトのソースのディレクトリ（zensical.toml、docs/、site/ がある場所）>
"""
import html
import os
import re
import sys
import tomllib
import urllib.parse

ROOT = os.path.abspath(sys.argv[1])
with open(os.path.join(ROOT, "zensical.toml"), "rb") as f:
    site_url = tomllib.load(f)["project"]["site_url"]

URL = re.compile(re.escape(site_url) + r"[^\s)\"'<>`]*")
errors = []
checked = 0
for folder, _, files in os.walk(os.path.join(ROOT, "docs")):
    for name in files:
        if not name.endswith(".md"):
            continue
        source = os.path.join(folder, name)
        with open(source, encoding="utf-8") as f:
            text = f.read()
        for url in sorted(set(URL.findall(text))):
            checked += 1
            path, _, anchor = url[len(site_url):].partition("#")
            target = os.path.join(ROOT, "site", urllib.parse.unquote(path))
            if os.path.isdir(target):
                target = os.path.join(target, "index.html")
            where = os.path.relpath(source, ROOT)
            if not os.path.isfile(target):
                errors.append(f"{where}: ページがありません: {url}")
                continue
            if anchor:
                with open(target, encoding="utf-8") as f:
                    page = html.unescape(f.read())
                wanted = urllib.parse.unquote(anchor)
                if f'id="{wanted}"' not in page and f'name="{wanted}"' not in page:
                    errors.append(f"{where}: 見出しがありません: {url}")

for line in errors:
    print(line, file=sys.stderr)
print(f"このサイトの URL で書いたリンク: {checked} か所、うち行き先が無いもの: {len(errors)} か所")
sys.exit(1 if errors else 0)
