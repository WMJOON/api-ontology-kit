---
name: domain-ontology-kit
version: 0.2.0
description: 프로젝트 안에 TTL 정본 도메인 온톨로지 폴더(ontology/)를 만들고 운영하는 키트다. 구성은 TBox·ABox·SHACL shapes, 검증 파이프라인(IRI 린트 + pyshacl Core + pyoxigraph SPARQL 규칙), SPARQL 질의, 생성 문서, 위반 예시 테스트, 3단계 README다. API 프로필(--profile api)을 켜면 엔드포인트 고정 코드(EP-001), 파라미터·스키마·응답 코드, 엔드포인트 간 영향 관계, endpoints.md·CHANGELOG 생성과 영향도 질의가 더해진다. "도메인 온톨로지 만들어", "ontology 폴더 세팅", "API를 TTL로 관리", "TTL 정본 + SHACL 검증", "이 프로젝트에도 온톨로지 붙이자", "domain-ontology-kit"이라고 할 때 사용한다. SKB 저장소(ontology/semantic/<domain>, registry)의 온톨로지 작업에는 skb-ontology를 쓴다.
---

# domain-ontology-kit

정본은 data/의 TTL이다. docs/의 생성 문서와 질의 결과는 모두 TTL에서 나온다. 키트는 폴더를 만들고 스크립트를 공급만 한다. 만든 뒤에는 그 폴더의 README.md가 운영 규칙이다.

## 1. 새로 만들기

```bash
python3 ~/.claude/skills/domain-ontology-kit/scripts/init_ontology.py <프로젝트>/ontology \
  --prefix acme --ns http://example.org/acme# --name "애크미" [--profile api]
```

- **값 확인**: 접두사·네임스페이스·표시 이름은 사용자에게 묻고 정한다. 이름을 임의로 짓지 않는다. API 문서·OpenAPI가 정본에 들어가면 `--profile api`를 제안한다.
- **대상 폴더**: 없거나 비어 있어야 한다.
- **생성 후 점검**: 만든 뒤 validate → build_docs → test_validation을 한 번 돌린다. 셋 다 0으로 끝나야 정상이다. 커밋은 하지 않는다.
- **필요 패키지**: pyoxigraph, pyshacl, rdflib(requirements.txt). 없으면 설치 방법(가상환경 등)을 사용자에게 먼저 묻는다.

## 2. 이후 작업 (생성된 폴더 안에서)

1. TTL 수정. 클래스·속성은 *.tbox.ttl에 rdfs:label과 rdfs:comment를 함께 쓴다. 개체는 *.abox.ttl에 둔다. 이름은 docs/iri-naming-convention.md를 따른다.
2. `python3 scripts/validate.py`를 실행해 위반 0건을 확인한다.
3. `python3 scripts/build_docs.py`로 생성 문서를 다시 만든다.
4. 검증 규칙을 고쳤으면 tests/fixtures/*.ttl에 위반 예시와 `# expect: [core|sparql|lint] | IRI 일부 | 메시지 일부` 주석을 넣는다. 그다음 `python3 tests/test_validation.py`를 실행한다.

새 클래스·속성·개체 이름은 후보를 사용자에게 보여 주고 정한다. 확인되지 않은 연결은 note에 `[추정]`을 달고 README 3.4 알려진 한계에 적는다. 비밀값은 기록하지 않는다. 운영 서버는 사용자 확인 없이 호출하지 않는다.

## 3. 구성 원리 (스크립트를 고칠 때만)

- **설정 파일 없음**: 파일은 `data/*.tbox.ttl`, `*.abox.ttl`, `*.shapes.ttl`을 glob으로 찾는다. 네임스페이스는 TBox owl:Ontology의 `vann:preferredNamespaceUri`/`vann:preferredNamespacePrefix`에서 읽는다(scripts/onto.py). 둘 다 없으면 owl:Ontology IRI와 @prefix 선언에서 찾는다.
- **validate.py**: SHACL Core는 pyshacl로, `sh:sparql`은 `$this`를 `?this`로 바꿔 pyoxigraph로 실행한다. `sh:targetClass`가 있으면 그 클래스의 개체만 위반으로 센다.
- **build_docs.py**: ontology-model.md를 만들고, `scripts/build_*_doc.py`가 있으면 이어서 실행한다. 프로필이나 프로젝트가 문서 생성기를 더할 때는 이 이름 규칙을 따른다.
- **프로필 구조**: `template/<프로필>/`의 파일을 코어 위에 더하는 방식이다. README와 이름 규칙 문서의 `{{PROFILE:키}}` 자리는 `fragments/키.md`로 채운다.

## 4. 기존 ontology 폴더에 스크립트만 넣기

```bash
python3 .../init_ontology.py <기존 폴더> --scripts-only [--profile api]          # 덮어쓸 목록만 보여 줌
python3 .../init_ontology.py <기존 폴더> --scripts-only [--profile api] --force  # 사용자 확인 후
python3 .../init_ontology.py <기존 폴더> --scripts-only [--profile api] --link --force  # 사본을 심링크로 전환
```

- **`--link`**: 공급 스크립트(scripts/*.py, tests/test_validation.py)를 키트 원본을 가리키는 심링크로 둔다. 새 폴더 생성에도 붙일 수 있다. 링크 대상은 실행한 init_ontology.py 경로 기준이다. 사본으로 되돌리려면 `--link` 없이 `--scripts-only --force`를 실행한다.
- **트레이드오프**: 키트 수정이 모든 링크 폴더에 즉시 반영되지만, 키트가 없는 기기에서는 동작하지 않는다. 기본은 사본이다.
- 데이터·질의·문서는 건드리지 않는다. 덮어쓰기 전에 사용자에게 목록을 보여 준다.
- test_validation.py는 fixture 주석의 `# expect:`를 읽는다. 기존 EXPECTED 표가 있으면 fixture 주석으로 옮긴다.
- build_docs.py는 docs/ontology-model.md를 생성 문서로 덮어쓴다. 손으로 쓴 ontology-model.md가 있으면 먼저 다른 이름으로 옮길지 묻는다.
- API 프로필의 build_endpoint_doc.py는 관리자 인증 속성으로 `requiresAdminAuth`를 쓴다. 기존 데이터의 속성 이름이 다르면 그 폴더의 생성기를 그대로 두고 `--profile api`를 빼고 갱신한다.

## 경계

- **skb-ontology**: SKB 저장소(registry, evidence, `ontology/semantic/<domain>`)의 온톨로지 작업.
- **rfp-qa-kit**: QA 저장소(RFP → 정책 → TC).
- **document-design-system**: 문서 자체를 RDF로 구조화하는 작업.
