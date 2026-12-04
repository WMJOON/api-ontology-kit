#!/usr/bin/env python3
"""검증 규칙 자체를 검증한다.

1. 정본 데이터(data/)는 위반 0건으로 통과해야 한다.
2. tests/fixtures/*.ttl(위반 예시)을 모두 더하면 기대한 위반이 하나도 빠짐없이 나와야 한다.
   기대 위반은 fixture 안에 아래 형식의 주석으로 적는다 (검사 종류 | 대상 IRI 일부 | 메시지 일부).
     # expect: [sparql] | EP-901 | 다른 엔드포인트와 겹치면
   규칙을 추가하면 fixture에 위반 예시와 expect 주석을 함께 넣는다.

사용: python3 tests/test_validation.py
"""
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VALIDATE = os.path.join(ROOT, "scripts", "validate.py")
FIXTURES = sorted(glob.glob(os.path.join(ROOT, "tests", "fixtures", "*.ttl")))


def expectations():
    out = []
    for f in FIXTURES:
        for line in open(f, encoding="utf-8"):
            line = line.strip()
            if line.startswith("# expect:"):
                kind, iri, msg = (x.strip() for x in line[len("# expect:"):].split("|", 2))
                out.append((os.path.basename(f), kind, iri, msg))
    return out


def run(*args):
    return subprocess.run([sys.executable, VALIDATE, *args], capture_output=True, text=True)


def main():
    ok = True
    r = run()
    if r.returncode != 0:
        ok = False
        print("FAIL 정본 데이터가 검증을 통과하지 못함\n" + r.stdout + r.stderr)
    else:
        print("PASS 정본 데이터 위반 0건")

    exp = expectations()
    if not exp:
        print("FAIL tests/fixtures/*.ttl 에 '# expect:' 주석이 없다")
        sys.exit(1)
    r = run(*[a for f in FIXTURES for a in ("--extra", f)])
    lines = r.stdout.splitlines()
    if r.returncode != 1:
        ok = False
        print("FAIL 위반 예시를 넣었는데 종료 코드가 1이 아님\n" + r.stderr)
    for src, kind, iri, msg in exp:
        hit = any(l.startswith(kind) and iri in l and msg in l for l in lines)
        print(("PASS " if hit else "FAIL ") + f"{kind} {iri}: {msg}  ({src})")
        ok &= hit
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
