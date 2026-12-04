#!/usr/bin/env python3
"""TBox·ABox를 읽어 SPARQL 질의(.rq)를 실행하고 탭 구분 표로 출력한다.

사용: python3 scripts/run_query.py queries/class_counts.rq
"""
import sys

import pyoxigraph as ox

import onto


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    res = onto.load_store().query(open(sys.argv[1], encoding="utf-8").read())
    if isinstance(res, ox.QueryBoolean):
        print(bool(res))
        return
    names = [v.value for v in res.variables]
    print("\t".join(names))
    for row in res:
        print("\t".join("" if row[n] is None else getattr(row[n], "value", str(row[n])) for n in names))


if __name__ == "__main__":
    main()
