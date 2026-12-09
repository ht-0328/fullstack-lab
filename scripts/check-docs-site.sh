#!/usr/bin/env bash
# 文書のサイトのソースをビルドして、リンク切れが無いことを確かめる。
#   1. Zensical で docs/ を HTML にする（相対リンクの行き先が無いと失敗する）
#   2. Swagger UI のページと OpenAPI の仕様を、サイトに足す
#   3. サイトの URL で書いたリンクの行き先が、ビルドしたサイトにあることを確かめる
# 使い方: ./scripts/check-docs-site.sh <./scripts/build-docs-site.sh の出力先>
# Zensical は Python の公式のイメージの中で動かすので、ホストに Python と Zensical は要らない。
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="$(realpath "${1:?./scripts/build-docs-site.sh の出力先を指定してください}")"

docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$OUT:/site" -w /site python:3.12-slim \
  sh -c 'pip install --quiet --user --no-warn-script-location --disable-pip-version-check -r requirements.txt && /tmp/.local/bin/zensical build --clean --strict'
rm -rf "$OUT/.cache"
cp -r "$OUT/swagger" "$OUT/site/swagger"
python3 docs-site/check-site-links.py "$OUT"
