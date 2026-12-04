# IRI 네이밍 컨벤션

{{PREFIX}}: 네임스페이스(<{{NS}}>)의 IRI 로컬 이름 규칙이다. [lint_iri.py](../scripts/lint_iri.py)로 강제한다.

---

## 규칙 요약

| 대상 | 규칙 | 정규식 | 예시 |
| --- | --- | --- | --- |
| 클래스 (owl:Class) | PascalCase | `^[A-Z][A-Za-z0-9]*$` | SourceDocument |
| 속성 (owl:ObjectProperty, owl:DatatypeProperty, owl:AnnotationProperty) | camelCase | `^[a-z][A-Za-z0-9]*$` | statedIn, documentDate |
| 개체 (ABox) | 조각을 밑줄(_)로 잇는다 | `^SEG(_SEG)*$` | Source_Init-20261204 |

개체의 조각(SEG)은 다음 둘 중 하나다.

| 조각 종류 | 정규식 | 예시 |
| --- | --- | --- |
| PascalCase 조각 | `[A-Z][A-Za-z0-9]*` | Source, Rule01, Rc200 |
| 하이픈 코드 | `[A-Za-z0-9]+(-[A-Za-z0-9]+)+` | EP-053, Init-20261204 |

- 영문과 숫자만 쓴다. 하이픈(-)은 코드 안에서만, 밑줄(_)은 조각을 이을 때만 쓴다.
- 숫자만으로 된 조각은 쓰지 않는다. 앞에 의미를 붙인다 (예시: 200 대신 Rc200, 01 대신 Rule01).
- snake_case, 소문자로 시작하는 개체 조각, 연속 밑줄은 쓰지 않는다.
- 원래 이름에 snake_case나 특수문자가 있으면(예시: chatroom_id) 구분자로 나눠 PascalCase로 붙이고(ChatroomId), 원래 이름은 별도 속성에 그대로 둔다.

---

## 개체 이름 패턴

개체는 "종류 조각" 뒤에 "식별 조각"을 붙인다. 고정 코드가 있는 개체는 코드가 맨 앞에 온다. 새 클래스를 만들면 이 표에 패턴을 한 줄 더한다.

| 개체 종류 | 클래스 | 패턴 | 예시 |
| --- | --- | --- | --- |
| 출처 문서 | SourceDocument | Source_이름-기준일 | Source_Init-20261204 |
{{PROFILE:naming_rows}}

{{PROFILE:naming_section}}---

## 린트 실행

```bash
python3 scripts/lint_iri.py
```

- 통과하면 IRI 개수를 출력하고 종료 코드 0으로 끝난다.
- 위반이 있으면 종류(class, property, individual, undefined)와 IRI를 나열하고 종료 코드 1로 끝난다. undefined는 참조만 되고 주어로 정의되지 않은 IRI다.
- 보통은 [validate.py](../scripts/validate.py)로 린트와 SHACL 검증을 함께 돌린다.
- 외부 표준 어휘(skos:, rdfs:, owl:, vann:)는 이 규칙의 대상이 아니다.
