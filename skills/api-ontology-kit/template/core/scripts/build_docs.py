#!/usr/bin/env python3
"""생성 문서를 다시 만든다. TTL이 정본이므로 생성 문서는 직접 고치지 않는다.

1. docs/ontology-model.md: TBox의 클래스·속성 표 (rdfs:label, rdfs:comment, 개체 수)
2. scripts/build_*_doc.py가 더 있으면 차례로 실행한다 (프로필이 더한 문서 생성기)

사용: python3 scripts/build_docs.py
"""
import glob
import os
import subprocess
import sys

# 심링크로 연동해도 프로젝트 쪽 scripts/의 onto.py를 쓰도록, realpath가 아닌 실행 경로의 폴더를 먼저 둔다.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onto

Q_CLASS = """
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?c (SAMPLE(?l) AS ?label) (SAMPLE(?cm) AS ?comment) (SAMPLE(?sup) AS ?super) (COUNT(DISTINCT ?i) AS ?n) WHERE {
  ?c a owl:Class . FILTER(STRSTARTS(STR(?c), "%(ns)s"))
  OPTIONAL { ?c rdfs:label ?l } OPTIONAL { ?c rdfs:comment ?cm } OPTIONAL { ?c rdfs:subClassOf ?sup }
  OPTIONAL { ?i a ?c }
} GROUP BY ?c ORDER BY ?c
"""
Q_PROP = """
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?p ?kind (SAMPLE(?d) AS ?domain) (SAMPLE(?r) AS ?range) (SAMPLE(?cm) AS ?comment) WHERE {
  VALUES ?kind { owl:ObjectProperty owl:DatatypeProperty owl:AnnotationProperty }
  ?p a ?kind . FILTER(STRSTARTS(STR(?p), "%(ns)s"))
  OPTIONAL { ?p rdfs:domain ?d } OPTIONAL { ?p rdfs:range ?r } OPTIONAL { ?p rdfs:comment ?cm }
} GROUP BY ?p ?kind ORDER BY ?kind ?p
"""
KIND = {"ObjectProperty": "관계", "DatatypeProperty": "값", "AnnotationProperty": "주석"}
STD = {"http://www.w3.org/2001/XMLSchema#": "xsd:", "http://www.w3.org/2000/01/rdf-schema#": "rdfs:",
       "http://www.w3.org/2004/02/skos/core#": "skos:", "http://www.w3.org/2002/07/owl#": "owl:"}


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


def main():
    prefix, ns = onto.namespace()
    p = f"{prefix}:" if prefix else ""

    def short(term):
        if term is None:
            return ""
        v = term.value
        if v.startswith(ns):
            return p + v[len(ns):]
        for base, sp in STD.items():
            if v.startswith(base):
                return sp + v[len(base):]
        return v

    def val(term):
        return "" if term is None else cell(term.value)

    store = onto.load_store()
    classes = list(store.query(Q_CLASS % {"ns": ns}))
    props = list(store.query(Q_PROP % {"ns": ns}))
    tboxes = ", ".join(f"[{os.path.basename(f)}](../data/{os.path.basename(f)})" for f in onto.tbox_files())

    lines = ["# 온톨로지 모델", "",
             f"TBox({tboxes})에서 생성한 클래스·속성 목록이다. 직접 고치지 않고 [build_docs.py](../scripts/build_docs.py)로 다시 만든다. "
             "설명을 바꾸려면 TBox의 rdfs:comment를 고친다. 이름 규칙은 [iri-naming-convention.md](./iri-naming-convention.md)를 따른다.",
             "", f"클래스 {len(classes)}개, 속성 {len(props)}개.", "", "---", "", "## 클래스", "",
             "| 클래스 | 이름 | 상위 클래스 | 설명 | 개체 수 |", "| --- | --- | --- | --- | --- |"]
    for r in classes:
        lines.append(f"| {short(r['c'])} | {val(r['label'])} | {short(r['super'])} | {val(r['comment'])} | {r['n'].value} |")
    lines += ["", "---", "", "## 속성", "", "| 속성 | 종류 | 정의역 | 치역 | 설명 |", "| --- | --- | --- | --- | --- |"]
    for r in props:
        kind = KIND.get(r["kind"].value.rsplit("#", 1)[-1], "")
        lines.append(f"| {short(r['p'])} | {kind} | {short(r['domain'])} | {short(r['range'])} | {val(r['comment'])} |")
    out = os.path.join(onto.DOCS, "ontology-model.md")
    os.makedirs(onto.DOCS, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {out}: 클래스 {len(classes)}, 속성 {len(props)}")

    for script in sorted(glob.glob(os.path.join(onto.ROOT, "scripts", "build_*_doc.py"))):
        r = subprocess.run([sys.executable, script])
        if r.returncode != 0:
            sys.exit(r.returncode)


if __name__ == "__main__":
    main()
