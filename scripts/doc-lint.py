#!/usr/bin/env python3
"""docs/ の文書の形式を機械的に確かめる（doc-review が判定を揺らさないように、機械で決まる項目だけを見る）。

使い方:
  python3 scripts/doc-lint.py                 # docs/ の全文書
  python3 scripts/doc-lint.py docs/README.md  # 指定した文書だけ

確かめること（番号は docs/README.md の決まり）:
  F-2  先頭の表の 7 項目（docs/design/<フォルダ>/ の設計の文書は除く）。ADR の状態の行
  F-5  相対リンクの先（ファイルと見出し）があること。リンクの表示文言がパスのままでないこと
  W-6  1 段落が 4 文まで（箇条書き、引用、コードブロックは除く）。表のセルも 1 段落として数える。括弧の中は 2 文まで
  W-9  architecture/ の「用語」で決めた言い換え（本文で「版」と書かない）

1 件でも見つかれば終了コード 1 を返す。評価の記録（docs/review/docs-*.md）、ADR のテンプレート（TEMPLATE.md）、仕様から生成した文書（docs/reference/）は対象外。
"""
import glob
import os
import re
import sys
import unicodedata

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
HEADER_ITEMS = ["発信日", "最終確認日", "想定読者（宛先）", "この文書を読んだあと読者ができること"]


def slug(heading: str) -> str:
    """GitHub の見出しアンカーの作り方に合わせる。"""
    s = heading.strip().lower()
    s = re.sub(r"`", "", s)
    out = []
    for ch in s:
        cat = unicodedata.category(ch)
        if ch in "-_ " or cat[0] in ("L", "N"):
            out.append("-" if ch == " " else ch)
    return "".join(out)


def headings(path: str) -> set:
    found, in_code = set(), False
    for line in open(path, encoding="utf-8"):
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and re.match(r"^#{1,6} ", line):
            found.add(slug(re.sub(r"^#{1,6} ", "", line)))
    return found


def targets() -> list:
    if len(sys.argv) > 1:
        return [os.path.normpath(p) for p in sys.argv[1:]]
    files = glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True)
    # docs/reference/ は OpenAPI の仕様から生成した文書なので、対象にしない（直すのは仕様の側）
    generated = os.path.join(ROOT, "docs", "reference") + os.sep
    return sorted(f for f in files
                  if not os.path.basename(f).startswith("docs-") and os.path.basename(f) != "TEMPLATE.md"
                  and not f.startswith(generated))


def check(path: str) -> list:
    rel = os.path.relpath(path, ROOT)
    text = open(path, encoding="utf-8").read()
    lines = text.split("\n")
    problems = []

    # F-2 先頭の表
    area_doc = re.search(r"^docs/design/[a-z]+/[^/]+\.md$", os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, "/")) is not None  # 設計の文書は先頭の表を置かない
    for item in ([] if area_doc else HEADER_ITEMS):
        if not re.search(rf"^\| {re.escape(item)} \|", text, re.M):
            problems.append(("F-2", 1, f"先頭の表に「{item}」が無い"))
    if re.match(r".*docs/adr/ADR-\d{4}", path) and "> **状態: " not in text:
        problems.append(("F-2", 1, "状態の行（> **状態: 〜。**）が無い"))

    # F-5 リンク
    in_code = False
    for n, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        for label, target in re.findall(r"\[([^\]]+)\]\(([^)\s]+)\)", line):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            file_part, _, anchor = target.partition("#")
            dest = os.path.normpath(os.path.join(os.path.dirname(path), file_part)) if file_part else path
            if not os.path.exists(dest):
                problems.append(("F-5", n, f"リンク先が無い: {target}"))
                continue
            if anchor and dest.endswith(".md") and anchor not in headings(dest):
                problems.append(("F-5", n, f"見出しが無い: {target}"))
            if label.startswith(("../", "./")) or (label == target and "/" in target):
                problems.append(("F-5", n, f"表示文言がパスのまま: [{label}]"))

    # W-6 段落の文数 / W-9 用語
    in_code, para, start = False, [], 0
    def sentences(text: str) -> int:
        body = re.sub(r"`[^`]*`", "", text)
        prev = None
        while prev != body:  # 入れ子の括弧も外す
            prev = body
            body = re.sub(r"\([^()]*\)|（[^（）]*）|「[^「」]*」", "", body)
        count = body.count("。")
        if body.strip() and not body.rstrip().endswith("。"):  # 「。」の無い最後の文も 1 文と数える
            count += 1
        return count

    def paren_sentences(text: str, n: int):
        """括弧（全角・半角）の中が 3 文以上なら W-6 として指摘する（括弧の中は 2 文まで）。"""
        body = re.sub(r"`[^`]*`|「[^「」]*」", "", text)
        depth, start_i = 0, None
        for i, ch in enumerate(body):
            if ch in "（(":
                if depth == 0:
                    start_i = i
                depth += 1
            elif ch in "）)" and depth:
                depth -= 1
                if depth == 0:
                    inner = body[start_i + 1:i]
                    count = inner.count("。")
                    tail = re.sub(r"\[[^\]]*\]\([^)]*\)", "", inner.rsplit("。", 1)[-1])
                    if count and re.search(r"[^\s、。（）()]", tail):  # 「。」の無い最後の文も数える（リンクだけの末尾は数えない）
                        count += 1
                    if count > 2:
                        problems.append(("W-6", n, f"括弧の中が {count} 文（2 文まで）"))

    def flush():
        count = sentences("".join(para))
        if count > 4:
            problems.append(("W-6", start, f"1 段落が {count} 文（4 文まで）"))
    for n, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        plain = line.strip()
        if plain and not re.match(r"^(\||#|>|- |\* |\d+\. |<!--)", plain):
            if not para:
                start = n
            para.append(plain)
        else:
            if para:
                flush()
            para = []
        if plain and not plain.startswith(("#", "<!--")):
            paren_sentences(plain, n)
        if plain.startswith("|"):
            for cell in re.sub(r"`[^`]*`", "", plain).strip("|").split("|"):
                count = sentences(cell)
                if count > 4:
                    problems.append(("W-6", n, f"表のセルが {count} 文（4 文まで）"))
        body = re.sub(r"`[^`]*`|「[^」]*」", "", line)
        if re.search(r"(?<![出])版(?!本)", body) and not plain.startswith(("#", "| バージョン |")):
            problems.append(("W-9", n, "「版」と書いている（用語の表では「バージョン」）"))
    if para:
        flush()

    return [(rel, *p) for p in problems]


def main() -> int:
    all_problems = []
    for path in targets():
        all_problems += check(path)
    for rel, rule, line, msg in all_problems:
        print(f"{rel}:{line}: {rule} {msg}")
    print(f"doc-lint: {len(all_problems)} 件")
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main())
