# {{NAME}} 도메인 온톨로지

{{NAME}}의 도메인 지식 정본이다. 개념·개체·관계를 RDF(Turtle)로 관리하고 SHACL로 검증하며 SPARQL로 조회한다. 접두사는 {{PREFIX}}: (<{{NS}}>)다.

이 문서는 세 단계로 읽는다. 1단계 핵심 규칙은 항상 지킨다. 2단계 작업별 안내에서 지금 할 일을 찾는다. 3단계 상세는 필요할 때만 본다.

---

## 1. 핵심 규칙

| 규칙 | 이유 |
| --- | --- |
| 정본은 data/의 TTL이다. 내용을 바꿀 때는 TTL을 고친다 | 문서와 데이터가 어긋나지 않게 하기 위해서다 |
| docs/의 생성 문서(ontology-model.md{{PROFILE:generated_docs}})는 직접 고치지 않는다 | 다음 생성 때 덮어써진다 |
| TTL을 고친 뒤에는 반드시 scripts/validate.py를 실행해 위반 0건을 확인한다 | 이름 규칙·필수 값·관계 무결성을 함께 검사한다 |
| 클래스·속성에는 rdfs:label과 rdfs:comment(한국어 설명)를 단다 | 생성 문서의 설명이 여기서 나온다 |
| 키·비밀번호·토큰 같은 비밀값은 기록하지 않는다 | 필요 여부만 속성으로 남긴다 |
| 확인되지 않은 내용은 note에 [추정]을 붙이고 3.4 알려진 한계에 적는다 | 추정이 사실처럼 굳지 않게 하기 위해서다 |
{{PROFILE:rules}}

---

## 2. 작업별 안내

| 하려는 일 | 먼저 볼 것 | 고칠 파일 | 실행 |
| --- | --- | --- | --- |
| 데이터 구조 파악 | [ontology-model.md](./docs/ontology-model.md) | - | queries/class_counts.rq |
| 출처 확인 | - | - | queries/source_coverage.rq |
{{PROFILE:tasks}}| 개체 추가·수정 | [iri-naming-convention.md](./docs/iri-naming-convention.md) | data/*.abox.ttl | validate.py → build_docs.py |
| 클래스·속성 추가 | [ontology-model.md](./docs/ontology-model.md), [iri-naming-convention.md](./docs/iri-naming-convention.md) | data/*.tbox.ttl (rdfs:comment 필수), 필요하면 data/*.shapes.ttl | validate.py → build_docs.py |
| 검증 규칙 추가 | data/*.shapes.ttl 머리 주석 | data/*.shapes.ttl, tests/fixtures/*.ttl (위반 예시와 `# expect:` 주석) | tests/test_validation.py |
| 외부 공유 | - | - | data/ 폴더를 통째로 전달 (ABox가 owl:imports로 TBox 참조) |

실행 명령은 모두 이 폴더에서 python3로 실행한다. 예시: python3 scripts/run_query.py queries/class_counts.rq

---

## 3. 상세

### 3.1 문서 지도 (읽는 순서)

| 순서 | 문서 | 내용 |
| --- | --- | --- |
| 1 | [ontology-model.md](./docs/ontology-model.md) | 클래스·속성 표 (생성 문서) |
{{PROFILE:doc_map}}| 끝 | [iri-naming-convention.md](./docs/iri-naming-convention.md) | IRI 이름 규칙과 린트. TTL을 고치기 전에 |

### 3.2 표준 작업 순서

```bash
# 1) data/의 TTL 수정
python3 scripts/validate.py              # 2) 린트 + SHACL 검증, 위반 0건 확인
python3 scripts/build_docs.py            # 3) 생성 문서 다시 만들기
python3 tests/test_validation.py         # 4) 검증 규칙을 고쳤을 때만
```

필요 패키지: requirements.txt (pyoxigraph, pyshacl, rdflib).

### 3.3 폴더 구조

```text
ontology/
├── README.md
├── requirements.txt
├── data/
│   ├── {{PREFIX}}.tbox.ttl          클래스·속성 정의와 한국어 설명
│   ├── {{PREFIX}}.abox.ttl          개체 데이터
│   ├── {{PREFIX}}.shapes.ttl        SHACL 검증 규칙 (Core 제약 + SPARQL 규칙)
{{PROFILE:tree_data}}├── docs/
│   ├── ontology-model.md          클래스·속성 표 (생성 문서)
│   ├── iri-naming-convention.md   IRI 이름 규칙
{{PROFILE:tree_docs}}├── queries/
│   ├── class_counts.rq            클래스별 개체 수
│   ├── source_coverage.rq         출처 문서별 개체 수
{{PROFILE:tree_queries}}├── scripts/
│   ├── onto.py                    공통 설정 (파일 위치와 네임스페이스를 TTL에서 읽음)
│   ├── validate.py                린트 + SHACL 검증
│   ├── lint_iri.py                IRI 이름 규칙 린트
│   ├── run_query.py               질의 실행
│   ├── build_docs.py              생성 문서 다시 만들기
{{PROFILE:tree_scripts}}└── tests/
    ├── test_validation.py         검증 규칙 테스트
    └── fixtures/                  위반 예시 (# expect: 주석)
```

### 3.4 알려진 한계

- (아직 없음. 확인되지 않은 연결이나 출처 공백을 여기에 적는다.)
