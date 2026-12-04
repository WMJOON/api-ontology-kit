#!/usr/bin/env python3
"""TBox·ABox에서 엔드포인트 문서 세 개를 만든다 (API 프로필). build_docs.py가 함께 실행한다.

- docs/endpoints.md: 활성 엔드포인트 (Status_Delete가 아니고 inUse false가 아님)
- docs/endpoints_inactive.md: 비활성 엔드포인트 (Status_Delete가 아니지만 inUse false)
- docs/CHANGELOG.md: 삭제 이력 (Status_Delete, 출처 문서 기준일별)

TTL이 정본이므로 세 문서는 직접 고치지 않는다.
사용: python3 scripts/build_endpoint_doc.py
"""
import os
import sys
from collections import OrderedDict

# 심링크로 연동해도 프로젝트 쪽 scripts/의 onto.py를 쓰도록, realpath가 아닌 실행 경로의 폴더를 먼저 둔다.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onto

Q = """
PREFIX p: <%(ns)s>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?tag ?tagNote ?domain ?code ?method ?path ?label ?deleted ?admin ?toBe ?inf ?note ?date ?inUse ?scope WHERE {
  ?e a p:Endpoint ; skos:notation ?code ; p:method ?method ; p:asIsPath ?path ; p:lifecycleStatus ?st ; p:hasTag ?t .
  ?t rdfs:label ?tag .
  OPTIONAL { ?t rdfs:comment ?tagNote }
  OPTIONAL { ?t p:tagDomain ?domain }
  BIND(?st = p:Status_Delete AS ?deleted)
  OPTIONAL { ?e rdfs:label ?label }
  OPTIONAL { ?e p:requiresAdminAuth ?admin }
  OPTIONAL { ?e p:toBePath ?toBe }
  OPTIONAL { ?e p:note ?note }
  OPTIONAL { ?e p:inUse ?inUse }
  OPTIONAL { ?e p:influenceScope ?scope }
  OPTIONAL { ?e p:statedIn/p:documentDate ?date }
  OPTIONAL {
    SELECT ?e (GROUP_CONCAT(?ic; separator=" ") AS ?inf) WHERE { ?e p:affectsResponseOf ?x . ?x skos:notation ?ic } GROUP BY ?e
  }
}
"""
FIELDS = ("tag", "tagNote", "domain", "code", "method", "path", "label", "deleted", "admin", "toBe", "inf", "note", "date", "inUse", "scope")
SCOPE_LABEL = {"global": "글로벌", "tenant": "테넌트", "workspace": "워크스페이스", "resource": "리소스", "session": "세션"}
HEAD = "| 코드 | 메서드 | 경로 | 설명 | 관리자 인증 | 영향 범위 | 영향 API |"
SEP = "| --- | --- | --- | --- | --- | --- | --- |"


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


def grouped(items):
    """상위 묶음(tagDomain) → API 그룹 → 엔드포인트."""
    out = OrderedDict()
    for r in sorted(items, key=lambda r: (r["domain"] or "~", r["tag"], r["code"])):
        out.setdefault(r["domain"] or "기타", OrderedDict()).setdefault(r["tag"], []).append(r)
    return out


def row(r, with_tobe=True):
    path = r["path"] + (f" (정리 후: {r['toBe']})" if with_tobe and r["toBe"] else "")
    inf = " ".join(f"`{c}`" for c in sorted(r["inf"].split())) if r["inf"] else ""
    return "| " + " | ".join([f"`{r['code']}`", r["method"], cell(path), cell(r["label"]),
                              "✓" if r["admin"] == "true" else "", SCOPE_LABEL.get(r["scope"], r["scope"]), inf]) + " |"


def section(items, with_tobe):
    lines = []
    for dom, tags in grouped(items).items():
        lines += [f"## {dom}", ""]
        for tag, rs in tags.items():
            lines += [f"### {tag}", ""] + ([cell(rs[0]["tagNote"]), ""] if rs[0]["tagNote"] else [])
            lines += [HEAD, SEP] + [row(r, with_tobe) for r in rs] + [""]
        lines += ["---", ""]
    return lines


def write(path, lines):
    while lines and lines[-1] in ("", "---"):
        lines.pop()
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    _, ns = onto.namespace()
    store = onto.load_store()
    uniq = {}
    for res in store.query(Q % {"ns": ns}):
        r = {n: ("" if res[n] is None else res[n].value) for n in FIELDS}
        k = r["code"]  # 출처가 여러 개면 행이 겹친다. 가장 이른 기준일 하나만 남긴다.
        if k not in uniq or (r["date"] and (not uniq[k]["date"] or r["date"] < uniq[k]["date"])):
            uniq[k] = r
    rows = list(uniq.values())
    deleted = [r for r in rows if r["deleted"] == "true"]
    inactive = [r for r in rows if r["deleted"] != "true" and r["inUse"] == "false"]
    active = [r for r in rows if r["deleted"] != "true" and r["inUse"] != "false"]
    admin = sum(r["admin"] == "true" for r in active)
    src = "ABox(data/*.abox.ttl)에서 생성하며, 직접 고치지 않고 [build_docs.py](../scripts/build_docs.py)로 다시 만든다."
    os.makedirs(onto.DOCS, exist_ok=True)

    write(os.path.join(onto.DOCS, "endpoints.md"), [
        "# 엔드포인트 목록", "",
        f"활성 엔드포인트(유지 판정이고 현재 사용 중) 목록이다. {src} 사용하지 않는 엔드포인트는 [endpoints_inactive.md](./endpoints_inactive.md), 삭제된 엔드포인트는 [CHANGELOG.md](./CHANGELOG.md)에 있다.",
        "", f"활성 엔드포인트 {len(active)}개, 그중 관리자 인증이 필요한 엔드포인트는 {admin}개다.", "",
        "코드는 엔드포인트마다 고정으로 부여한 식별자(`EP-001` 형식)다. 영향 범위는 호출 결과가 미치는 범위이고 글로벌이 가장 넓다. "
        "영향 API는 이 엔드포인트를 호출하면 응답이 달라질 수 있는 엔드포인트의 코드다. 순위는 [endpoint_impact_rank.rq](../queries/endpoint_impact_rank.rq)로 본다.",
        "", "---", ""] + section(active, True))
    write(os.path.join(onto.DOCS, "endpoints_inactive.md"), [
        "# 비활성 엔드포인트 목록", "",
        f"유지 판정이지만 현재 사용하지 않는 엔드포인트(inUse false)다. {src}", "",
        f"비활성 엔드포인트 {len(inactive)}개. 다시 쓰게 되면 TTL에서 inUse를 지우거나 true로 바꾼다.", "", "---", ""]
        + section(inactive, False))

    by_date = OrderedDict()
    for r in sorted(deleted, key=lambda r: (r["date"], r["code"])):
        by_date.setdefault(r["date"] or "날짜 미상", []).append(r)
    cl = ["# CHANGELOG", "", f"엔드포인트 삭제 이력이다(Status_Delete, 출처 문서 기준일별). {src}", "", "---", ""]
    for d in sorted(by_date, reverse=True):
        cl += [f"## {d}", "", "### 삭제", "", "| 코드 | 그룹 | 메서드 | 경로 | 설명 | 사유 |", "| --- | --- | --- | --- | --- | --- |"]
        cl += ["| " + " | ".join([f"`{r['code']}`", r["tag"], r["method"], cell(r["path"]), cell(r["label"]), cell(r["note"])]) + " |"
               for r in by_date[d]]
        cl += ["", "---", ""]
    write(os.path.join(onto.DOCS, "CHANGELOG.md"), cl)
    print(f"wrote docs/endpoints.md ({len(active)}), endpoints_inactive.md ({len(inactive)}), CHANGELOG.md ({len(deleted)})")


if __name__ == "__main__":
    main()
