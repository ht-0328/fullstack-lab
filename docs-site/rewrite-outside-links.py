#!/usr/bin/env python3
"""複製した docs/ の中で、docs/ の外を指す相対リンクを、GitHub の URL に書き換える。

集約リポジトリの文書は、AGENTS.md やサブモジュールの中のファイルへ、相対リンクでつないでいる。
公開用のリポジトリ fullstack-lab-docs には docs/ しか無いので、そのままではリンクが切れる。

使い方: rewrite-outside-links.py <集約リポジトリのルート> <複製した docs/>
"""
import configparser
import os
import re
import sys

src_root = os.path.realpath(sys.argv[1])
docs = sys.argv[2]
src_docs = os.path.join(src_root, "docs")

AGGREGATE = "https://github.com/ht-0328/fullstack-lab"

# サブモジュールのフォルダと、そのリポジトリの URL（.gitmodules から読む）
submodules = {}
modules = configparser.ConfigParser()
modules.read(os.path.join(src_root, ".gitmodules"), encoding="utf-8")
for section in modules.sections():
    submodules[modules[section]["path"]] = re.sub(r"\.git$", "", modules[section]["url"])


def github_url(path):
    """集約リポジトリのルートからのパスを、GitHub の URL にする。"""
    kind = "tree" if os.path.isdir(os.path.join(src_root, path)) else "blob"
    for folder, url in submodules.items():
        if path == folder:
            return url
        if path.startswith(folder + "/"):
            return f"{url}/{kind}/main/{path[len(folder) + 1:]}"
    return f"{AGGREGATE}/{kind}/main/{path}"


LINK = re.compile(r"\]\(([^)\s]+)\)")
count = 0
for folder, _, files in os.walk(docs):
    for name in files:
        if not name.endswith(".md"):
            continue
        copied = os.path.join(folder, name)
        # 複製する前にあった場所。相対リンクは、ここを起点にたどる
        original_dir = os.path.join(src_docs, os.path.relpath(folder, docs))

        def rewrite(match):
            global count
            target = match.group(1)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                return match.group(0)
            path, _, anchor = target.partition("#")
            resolved = os.path.normpath(os.path.join(original_dir, path))
            inside_docs = resolved == src_docs or resolved.startswith(src_docs + os.sep)
            if inside_docs or not os.path.exists(resolved):
                return match.group(0)
            url = github_url(os.path.relpath(resolved, src_root))
            count += 1
            return f"]({url}{'#' + anchor if anchor else ''})"

        with open(copied, encoding="utf-8") as f:
            text = f.read()
        replaced = LINK.sub(rewrite, text)
        if replaced != text:
            with open(copied, "w", encoding="utf-8") as f:
                f.write(replaced)

print(f"[docs] docs/ の外を指すリンクを {count} か所、GitHub の URL に書き換えた")
