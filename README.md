# api-ontology-kit

API 명세와 도메인 지식을 RDF/OWL Turtle(TTL) 정본으로 관리하는 `ontology/` 폴더를 만들어 주는 Agent Skill입니다(Claude Code, Codex 등).
TBox·ABox·SHACL 규칙을 TTL로 두고, 린트 + SHACL Core 검증, SPARQL 규칙(pyoxigraph), 생성 문서, 질의, 위반 예시 테스트를 함께 만들어 줍니다.

## 들어 있는 것

- **새 폴더 생성**: `scripts/init_ontology.py`가 접두사·네임스페이스·이름을 받아 3단계 README(핵심 규칙 → 작업별 안내 → 상세)와 데이터·스크립트·테스트를 만들고 첫 검증까지 돌립니다.
- **API 프로필(`--profile api`)**: 엔드포인트(`EP-NNN` 고정 코드)·파라미터·스키마·응답 코드·영향 관계를 TTL로 관리하고, `endpoints.md`·`endpoints_inactive.md`·`CHANGELOG.md` 생성과 영향도 질의를 제공합니다.
- **코어**: 출처 문서(SourceDocument)와 statedIn, IRI 이름 규칙 린트, SHACL Core + SPARQL 검증, `ontology-model.md` 생성, 질의 실행기. API 프로필 없이 일반 도메인 온톨로지에도 쓸 수 있습니다.
- **기존 폴더**: `--scripts-only`로 스크립트만 넣습니다. 덮어쓸 파일이 있으면 `--force` 없이는 멈춥니다.

## 설치

```bash
git clone https://github.com/WMJOON/api-ontology-kit.git
cp -R api-ontology-kit/skills/api-ontology-kit ~/.claude/skills/
```

생성된 폴더는 pyoxigraph, pyshacl, rdflib을 씁니다(`requirements.txt`).

## 사용

```bash
python3 skills/api-ontology-kit/scripts/init_ontology.py ./myproject/ontology \
  --prefix acme --ns http://example.org/acme# --name "애크미" --profile api
```

자세한 절차는 [skills/api-ontology-kit/SKILL.md](skills/api-ontology-kit/SKILL.md)를 보세요.

## 이전 이름

이전 이름은 `domain-ontology-kit`입니다. 기존 GitHub URL은 자동으로 이 저장소로 연결됩니다.

## 라이선스

[MIT](LICENSE)
