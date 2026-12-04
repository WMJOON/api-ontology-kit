#!/usr/bin/env python3
"""IRI 이름 규칙 린트. 규칙은 docs/iri-naming-convention.md에 있다.

- 클래스(owl:Class): PascalCase
- 속성(owl:ObjectProperty, owl:DatatypeProperty, owl:AnnotationProperty): camelCase
- 개체: 밑줄(_)로 이은 조각. 조각은 PascalCase 또는 하이픈 코드(EP-053, Init-20261204)
- 네임스페이스 안 IRI가 참조만 되고 주어로 정의되지 않으면 undefined

사용: python3 scripts/lint_iri.py [--extra FILE.ttl ...]   위반이 있으면 종료 코드 1
"""
import argparse
import os
import re
import sys

from rdflib import OWL, RDF, Graph, URIRef

# 심링크로 연동해도 프로젝트 쪽 scripts/의 onto.py를 쓰도록, realpath가 아닌 실행 경로의 폴더를 먼저 둔다.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onto

PASCAL = re.compile(r"^[A-Z][A-Za-z0-9]*$")
CAMEL = re.compile(r"^[a-z][A-Za-z0-9]*$")
SEG = r"(?:[A-Z][A-Za-z0-9]*|[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)"
INDIVIDUAL = re.compile(rf"^{SEG}(?:_{SEG})*$")
PROP_TYPES = (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", action="append", default=[], help="함께 검사할 추가 TTL")
    a = ap.parse_args()
    prefix, ns = onto.namespace()
    g = Graph()
    for f in onto.data_files() + a.extra:
        g.parse(f, format="turtle")

    classes = set(g.subjects(RDF.type, OWL.Class))
    props = {s for t in PROP_TYPES for s in g.subjects(RDF.type, t)}
    iris = {x for t in g for x in t if isinstance(x, URIRef) and str(x).startswith(ns)}

    errors = []
    for u in sorted(iris, key=str):
        local = str(u)[len(ns):]
        if u in classes:
            if not PASCAL.match(local):
                errors.append(("class", local, "PascalCase 이어야 한다"))
        elif u in props:
            if not CAMEL.match(local):
                errors.append(("property", local, "camelCase 여야 한다"))
        elif not INDIVIDUAL.match(local):
            errors.append(("individual", local, "PascalCase 또는 하이픈 코드 조각을 밑줄로 이어야 한다"))
        if u not in classes and u not in props and (u, None, None) not in g:
            errors.append(("undefined", local, "주어로 정의되지 않은 IRI"))

    shown = f"{prefix}:" if prefix else ns
    if errors:
        for kind, local, msg in errors:
            print(f"[{kind}] {shown}{local} - {msg}")
        print(f"\n위반 {len(errors)}건")
        sys.exit(1)
    print(f"OK: IRI {len(iris)}개 (클래스 {len(classes)}, 속성 {len(props)})")


if __name__ == "__main__":
    main()
