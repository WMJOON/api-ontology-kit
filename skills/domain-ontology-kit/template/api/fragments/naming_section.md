---

## 엔드포인트 코드

- 엔드포인트 IRI는 고정 코드(EP-001 형식)이며, 같은 값을 skos:notation에 둔다.
- 코드는 한 번 부여하면 바꾸지 않는다. 새 엔드포인트는 다음 번호를 받는다. 삭제된 엔드포인트의 번호도 다시 쓰지 않는다. 삭제는 개체를 지우지 않고 lifecycleStatus를 Status_Delete로 바꾸고 출처 문서를 단다.
- 코드에 해당하는 경로는 [endpoint_lookup.rq](../queries/endpoint_lookup.rq)로 조회한다.
- 문서에서 코드를 쓸 때는 `EP-001`처럼 백틱으로 감싼다. Mermaid 다이어그램 안에서는 감싸지 않는다.

