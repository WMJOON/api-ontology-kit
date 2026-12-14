#!/usr/bin/env python3
"""온톨로지 검증: IRI 린트 + SHACL Core(pyshacl) + SHACL SPARQL 규칙(pyoxigraph).

규칙 명세는 data/*.shapes.ttl이다.
- sh:property, sh:class, sh:in 같은 Core 제약은 pyshacl로 검사한다 (sh:sparql은 빼고 넘긴다).
- sh:sparql 제약은 질의의 $this를 ?this로 바꿔 pyoxigraph로 그래프 전체에 실행한다.
  sh:targetClass가 있으면 그 클래스 개체만 위반으로 센다.

사용
  python3 scripts/validate.py                    # data/ 검증
  python3 scripts/validate.py --extra FILE.ttl   # 추가 TTL(위반 예시 등)을 함께 로드
종료 코드: 위반이 없으면 0, 있으면 1
"""
import argparse
import os
import subprocess
import sys

import pyoxigraph as ox
from pyshacl import validate as shacl_validate
from rdflib import RDF, Graph, Namespace

# 심링크로 연동해도 프로젝트 쪽 scripts/의 onto.py를 쓰도록, realpath가 아닌 실행 경로의 폴더를 먼저 둔다.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onto

SH = Namespace("http://www.w3.org/ns/shacl#")


def core_shapes(shapes):
    """sh:sparql 트리플과 그 하위 노드를 뺀 Core 전용 shapes 그래프."""
    out = Graph()
    for p, n in shapes.namespaces():
        out.bind(p, n)
    drop = set(shapes.objects(None, SH.sparql))
    for t in shapes:
        if t[1] == SH.sparql or t[0] in drop:
            continue
        out.add(t)
    return out


def run_core(files, shapes):
    data = Graph()
    for f in files:
        data.parse(f, format="turtle")
    _, rg, _ = shacl_validate(data, shacl_graph=core_shapes(shapes), inference="none",
                              allow_warnings=True, meta_shacl=False)
    errs = []
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        focus, path, msg = rg.value(r, SH.focusNode), rg.value(r, SH.resultPath), rg.value(r, SH.resultMessage)
        errs.append(f"[core] {focus} {path or ''}: {msg}")
    return errs, len(data)


def run_sparql(files, shapes):
    store = ox.Store()
    for f in files:
        store.load(path=f, format=ox.RdfFormat.TURTLE)
    errs = []
    for shape in shapes.subjects(RDF.type, SH.NodeShape):
        cls = shapes.value(shape, SH.targetClass)
        for c in shapes.objects(shape, SH.sparql):
            q = str(shapes.value(c, SH.select)).replace("$this", "?this")
            msg = str(shapes.value(c, SH.message))
            for row in store.query(q):
                this = row["this"]
                if cls is not None and not bool(store.query(f"ASK {{ {this} a <{cls}> }}")):
                    continue
                errs.append(f"[sparql] {this.value}: {msg}")
    return errs


def run_lint(extra):
    cmd = [sys.executable, os.path.join(onto.ROOT, "scripts", "lint_iri.py")] + [a for f in extra for a in ("--extra", f)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 0:
        return []
    out = [f"[lint] {line}" for line in r.stdout.splitlines() if line.startswith("[")]
    return out or [f"[lint] 실행 실패: {r.stderr.strip()}"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--extra", action="append", default=[], help="함께 로드할 추가 TTL")
    a = ap.parse_args()
    extra = [os.path.abspath(f) for f in a.extra]
    files = onto.data_files() + extra
    shapes = Graph()
    for f in onto.shapes_files():
        shapes.parse(f, format="turtle")

    core, n = run_core(files, shapes)
    errs = run_lint(extra) + core + run_sparql(files, shapes)
    if errs:
        for e in errs:
            print(e)
        print(f"\n위반 {len(errs)}건")
        sys.exit(1)
    print(f"OK: 린트, SHACL Core, SPARQL 규칙 모두 통과 (트리플 {n}개)")


if __name__ == "__main__":
    main()
