| 엔드포인트 하나의 사용법 파악 | [endpoints.md](./docs/endpoints.md)에서 코드 확인 | - | queries/endpoint_usage.rq의 VALUES에 코드 넣고 run_query.py |
| 코드와 경로 서로 찾기 | - | - | queries/endpoint_lookup.rq |
| 호출 전 영향·위험 확인 | [endpoints.md](./docs/endpoints.md)의 영향 범위·영향 API 열 | - | queries/endpoint_impact_rank.rq, queries/impact_on_endpoint.rq |
| 관리자 인증이 필요한 API 확인 | [endpoints.md](./docs/endpoints.md)의 관리자 인증 열 | - | queries/admin_auth_endpoints.rq |
| 엔드포인트 추가·삭제·미사용 전환 | [iri-naming-convention.md](./docs/iri-naming-convention.md)의 엔드포인트 코드 절 | data/{{PREFIX}}-api.abox.ttl | validate.py → build_docs.py |
