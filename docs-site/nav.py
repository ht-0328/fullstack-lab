#!/usr/bin/env python3
"""docs/ のフォルダから、サイトのナビゲーション（zensical.toml の nav）を作る。

Zensical は、nav が無いとフォルダ名（Adr、Api など）をそのまま見出しにし、順序もアルファベット順になる。
ここで、フォルダの順序と日本語の呼び名を決める。ページの呼び名は、各文書の題名（1 つ目の見出し）がそのまま使われる。
文書を足したり消したりしても nav が合うように、scripts/build-docs-site.sh が毎回これを実行する。

使い方: nav.py <サイトのソースのディレクトリ（zensical.toml と docs/ がある場所）>
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(sys.argv[1])
DOCS = os.path.join(ROOT, "docs")
CONFIG = os.path.join(ROOT, "zensical.toml")
SWAGGER_UI = "https://ht-0328.github.io/fullstack-lab-docs/swagger/"

# フォルダの呼び名。並べた順に出す。ここに無いフォルダは、フォルダ名のまま、あとにアルファベット順で出す
LABELS = {
    "": {
        "architecture": "アーキテクチャ",
        "design": "設計の文書",
        "reference": "IF の文書",
        "adr": "ADR",
        "roadmap": "ロードマップ",
        "review": "評価の記録",
    },
    "design": {
        "web": "web（BFF と画面）",
        "api": "api（API）",
        "authz": "authz（認可 API）",
        "auth": "auth（認証 API）",
        "infra": "infra（インフラ）",
        "shared": "shared（領域をまたぐ仕組み）",
    },
    "reference": {"bff": "BFF", "api": "API", "authz": "認可 API", "auth": "認証 API"},
    "reference/*": {"Apis": "エンドポイント", "Models": "モデル"},
}


def labels_for(folder):
    if folder in LABELS:
        return LABELS[folder]
    return LABELS.get(os.path.dirname(folder) + "/*", {})


def section(folder):
    """フォルダ 1 つ分の nav を作る。README.md（フォルダのトップページ）、文書、下のフォルダの順に並べる。"""
    here = os.path.join(DOCS, folder)
    names = sorted(os.listdir(here))
    pages = [n for n in names if n.endswith(".md") and n != "README.md"]
    folders = [n for n in names if os.path.isdir(os.path.join(here, n))]
    labels = labels_for(folder)
    folders = [n for n in labels if n in folders] + [n for n in folders if n not in labels]

    items = []
    if "README.md" in names:
        items.append(os.path.join(folder, "README.md"))
    for name in pages:
        path = os.path.join(folder, name)
        # IF の文書のエンドポイントのページは、題名がどれも「エンドポイント」なので、ファイル名（TasksApi など）で呼ぶ
        items.append({name[:-3]: path} if os.path.basename(folder) == "Apis" else path)
    for name in folders:
        children = section(os.path.join(folder, name))
        if children:
            items.append({labels.get(name, name): children})
    return items


def to_toml(items, indent):
    """nav を TOML の配列にする。文字列は JSON と同じ書き方で書ける。"""
    pad = "  " * indent
    lines = []
    for item in items:
        if isinstance(item, str):
            lines.append(f"{pad}{json.dumps(item, ensure_ascii=False)},")
        else:
            (label, children), = item.items()
            key = json.dumps(label, ensure_ascii=False)
            if isinstance(children, str):
                lines.append(f"{pad}{{ {key} = {json.dumps(children)} }},")
            else:
                lines.append(f"{pad}{{ {key} = [")
                lines += to_toml(children, indent + 1)
                lines.append(f"{pad}] }},")
    return lines


nav = section("")
# Swagger UI はこのサイトの docs/ の外にあるので、IF の文書の次に、URL で足す
position = next(i for i, item in enumerate(nav) if isinstance(item, dict) and "IF の文書" in item) + 1
nav.insert(position, {"Swagger UI": SWAGGER_UI})

block = "\n".join(["nav = ["] + to_toml(nav, 1) + ["]"])
with open(CONFIG, encoding="utf-8") as f:
    config = f.read()
config, count = re.subn(r"(# nav:begin[^\n]*\n).*?(# nav:end)", lambda m: m.group(1) + block + "\n" + m.group(2), config, flags=re.S)
if count != 1:
    raise SystemExit("zensical.toml に、# nav:begin と # nav:end の行がありません")
with open(CONFIG, "w", encoding="utf-8") as f:
    f.write(config)
print("[nav] zensical.toml の nav を作り直した")
