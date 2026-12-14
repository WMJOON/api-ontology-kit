"""온톨로지 폴더 공통 설정. 파일 위치와 네임스페이스를 TTL에서 읽는다(별도 설정 파일 없음).

- 데이터: data/*.tbox.ttl, data/*.abox.ttl (여러 개면 모두 읽는다)
- 검증 규칙: data/*.shapes.ttl
- 네임스페이스: TBox의 owl:Ontology에 단 vann:preferredNamespaceUri / vann:preferredNamespacePrefix.
  없으면 owl:imports가 없는 owl:Ontology IRI에서 '#' 또는 '/' 뒤를 잘라 쓰고, 접두사는 TBox의 @prefix 선언에서 찾는다.
"""
import glob
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")


def tbox_files():
    return sorted(glob.glob(os.path.join(DATA, "*.tbox.ttl")))


def data_files():
    """TBox 다음 ABox 순서로 정본 데이터 파일 목록."""
    return tbox_files() + sorted(glob.glob(os.path.join(DATA, "*.abox.ttl")))


def shapes_files():
    return sorted(glob.glob(os.path.join(DATA, "*.shapes.ttl")))


def load_store(extra=()):
    import pyoxigraph as ox
    store = ox.Store()
    for f in data_files() + list(extra):
        store.load(path=f, format=ox.RdfFormat.TURTLE)
    return store


def namespace():
    """(prefix, namespace IRI)."""
    import pyoxigraph as ox
    store = ox.Store()
    for f in tbox_files():
        store.load(path=f, format=ox.RdfFormat.TURTLE)
    q = """
    PREFIX owl: <http://www.w3.org/2002/07/owl#>
    PREFIX vann: <http://purl.org/vocab/vann/>
    SELECT ?o ?ns ?p WHERE { ?o a owl:Ontology
      OPTIONAL { ?o vann:preferredNamespaceUri ?ns } OPTIONAL { ?o vann:preferredNamespacePrefix ?p }
      FILTER NOT EXISTS { ?o owl:imports ?i } } ORDER BY DESC(BOUND(?ns)) ?o"""
    for row in store.query(q):
        if row["ns"] is not None:
            return (row["p"].value if row["p"] is not None else ""), row["ns"].value
        iri = row["o"].value
        ns = iri[:max(iri.rfind("#"), iri.rfind("/")) + 1]
        return _declared_prefix(ns), ns
    raise SystemExit("TBox에서 owl:Ontology를 찾지 못했다 (data/*.tbox.ttl)")


def _declared_prefix(ns):
    for f in tbox_files():
        m = re.search(r"@prefix\s+([A-Za-z][\w-]*):\s*<" + re.escape(ns) + r">", open(f, encoding="utf-8").read())
        if m:
            return m.group(1)
    return ""
