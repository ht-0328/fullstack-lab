#!/usr/bin/env bash
# IF の文書（docs/reference/）が、仕様から生成し直したものと一致することを確かめる。
# 仕様を変えたのに生成し直していない変更と、IF の文書を手で直した変更を検出する。
# 設計: docs/design/shared/reference-docs-check.md
set -euo pipefail
cd "$(dirname "$0")/.."

for spec in api/openapi/api.yaml authz/openapi/authz.yaml auth/openapi/auth.yaml web/openapi/bff.yaml; do
  if [[ ! -f "$spec" ]]; then
    echo "仕様 $spec がありません。サブモジュールを取得してから実行してください（git submodule update --init）。" >&2
    exit 1
  fi
done

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

./scripts/generate-reference-docs.sh "$tmp" > /dev/null

if ! diff -r docs/reference "$tmp"; then
  echo >&2
  echo "IF の文書（docs/reference/）が、仕様から生成し直したものと一致しません。" >&2
  echo "./scripts/generate.sh（IF の文書だけなら ./scripts/generate-reference-docs.sh）で生成し直し、生成物をコミットしてください。" >&2
  echo "IF の文書は手で直しません。説明を直すときは、仕様（openapi/*.yaml）の description を直します。" >&2
  exit 1
fi
echo "IF の文書（docs/reference/）は、仕様と一致しています。"
