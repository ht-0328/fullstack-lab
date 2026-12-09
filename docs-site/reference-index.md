# IF の文書

この文書は、OpenAPI の仕様から生成した IF の文書の一覧である。

- エンドポイント、リクエスト、レスポンスの定義は、各リポジトリの仕様（`openapi/*.yaml`）にある
- このフォルダの文書は、仕様から GitHub Actions が生成したものである。手では直さない
- 同じ仕様は、[Swagger UI](https://ht-0328.github.io/fullstack-lab-docs/swagger/) でも読める

| IF | 仕様 | 提供するリポジトリ |
|---|---|---|
| [BFF](bff/README.md) | `web/openapi/bff.yaml` | [fullstack-lab-web](https://github.com/ht-0328/fullstack-lab-web) |
| [API](api/README.md) | `api/openapi/api.yaml` | [fullstack-lab-api](https://github.com/ht-0328/fullstack-lab-api) |
| [認可 API](authz/README.md) | `authz/openapi/authz.yaml` | [fullstack-lab-authz](https://github.com/ht-0328/fullstack-lab-authz) |
| [認証 API](auth/README.md) | `auth/openapi/auth.yaml` | [fullstack-lab-auth](https://github.com/ht-0328/fullstack-lab-auth) |
