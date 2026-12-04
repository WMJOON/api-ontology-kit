# domain-ontology-kit

프로젝트 안에 TTL 정본 도메인 온톨로지 폴더를 만드는 스킬이다. 사용법은 [SKILL.md](SKILL.md)에 있다.

```text
domain-ontology-kit/
├── SKILL.md
├── scripts/init_ontology.py     폴더 생성, 기존 폴더 스크립트 갱신(--scripts-only), 스크립트 심링크 연동(--link)
└── template/
    ├── core/                    모든 도메인 공통: README, data(TBox·ABox·shapes), docs, queries, scripts, tests
    └── api/                     API 프로필: 엔드포인트 TBox·shapes, 문서 생성기, 질의, 위반 예시, README 조각(fragments/)
```

출처와 설계 결정은 프로젝트의 working-memory/에 있다.
