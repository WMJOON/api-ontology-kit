#!/usr/bin/env python3
"""프로젝트 안에 TTL 정본 도메인 온톨로지 폴더를 만든다.

새로 만들기
  python3 init_ontology.py <대상 폴더> --prefix acme --ns http://example.org/acme# --name "애크미" [--profile api]
  대상 폴더는 없거나 비어 있어야 한다. 만든 뒤 validate → build_docs → test_validation을 한 번 돌린다.

기존 폴더의 스크립트만 최신으로 (데이터·문서·질의는 건드리지 않음)
  python3 init_ontology.py <기존 폴더> --scripts-only [--profile api] [--force] [--link]
  덮어쓸 파일이 있으면 목록만 보여 주고 멈춘다. --force를 붙여야 덮어쓴다.

--link: 공급 스크립트(scripts/*.py, tests/test_validation.py)를 복사하지 않고 키트 템플릿 원본을
  가리키는 심링크로 둔다. 키트를 고치면 바로 반영되지만, 키트가 없는 기기에서는 동작하지 않는다.
  링크 대상은 이 스크립트를 실행한 경로 기준이다(전역 스킬 경로로 실행하면 그 경로를 가리킨다).
  데이터·문서·질의·requirements.txt는 항상 복사한다. --scripts-only에서 --link 없이 실행하면 링크를 사본으로 되돌린다.
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL, "template")
PROFILES = ("api",)
SCRIPT_FILES = {  # --scripts-only로 갱신하는 파일 (템플릿 기준 상대 경로)
    "core": ["scripts/onto.py", "scripts/validate.py", "scripts/lint_iri.py", "scripts/run_query.py",
             "scripts/build_docs.py", "tests/test_validation.py", "requirements.txt"],
    "api": ["scripts/build_endpoint_doc.py"],
}
SKIP = {"fragments", "__pycache__", ".DS_Store"}


def supplied(profiles):
    """(프로필, 템플릿 기준 상대 경로) 목록."""
    return [(p, rel) for p in ("core", *profiles) for rel in SCRIPT_FILES[p]]


def install(p, rel, target, link):
    """공급 파일 하나를 사본 또는 심링크로 둔다. 기존 파일·링크는 지운다(링크 위에 복사하면 원본이 바뀐다)."""
    src, dst = os.path.join(TEMPLATE, p, rel), os.path.join(target, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.lexists(dst):
        os.remove(dst)
    if link and rel.endswith(".py"):
        os.symlink(src, dst)
        return f"link  {rel} -> {src}"
    shutil.copyfile(src, dst)
    if dst.endswith(".py"):
        os.chmod(dst, 0o755)
    return f"wrote {rel}"


def subst(text, values):
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def fragments(profiles):
    out = {}
    for p in profiles:
        d = os.path.join(TEMPLATE, p, "fragments")
        for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            key = os.path.splitext(name)[0]
            out[key] = out.get(key, "") + open(os.path.join(d, name), encoding="utf-8").read()
    return out


def render(text, values, frags):
    text = re.sub(r"\{\{PROFILE:([a-z_]+)\}\}\n?", lambda m: frags.get(m.group(1), ""), text)
    return subst(text, values)


def copy_tree(src_root, dst_root, values, frags):
    written = []
    for dirpath, dirnames, filenames in os.walk(src_root):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            if fn in SKIP:
                continue
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, src_root)
            dst = os.path.join(dst_root, subst(rel, values))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "w", encoding="utf-8") as f:
                f.write(render(open(src, encoding="utf-8").read(), values, frags))
            if dst.endswith(".py"):
                os.chmod(dst, 0o755)
            written.append(os.path.relpath(dst, dst_root))
    return written


def check(target):
    ok = True
    for cmd in (["scripts/validate.py"], ["scripts/build_docs.py"], ["tests/test_validation.py"]):
        r = subprocess.run([sys.executable, *cmd], cwd=target, capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()
        print(f"\n$ python3 {' '.join(cmd)}  (종료 코드 {r.returncode})")
        print("\n".join(tail[-25:]))
        ok &= r.returncode == 0
    return ok


def scripts_only(target, profiles, force, link):
    if not os.path.isdir(os.path.join(target, "data")):
        sys.exit(f"{target}/data 가 없다. 온톨로지 폴더가 맞는지 확인한다.")
    files = supplied(profiles)
    exists = [rel for _, rel in files if os.path.lexists(os.path.join(target, rel))]
    if exists and not force:
        print("덮어쓸 파일:\n  " + "\n  ".join(exists) + "\n확인했으면 --force를 붙여 다시 실행한다.")
        sys.exit(2)
    for p, rel in files:
        print(install(p, rel, target, link))
    print("\n기대 위반은 이제 tests/fixtures/*.ttl 의 '# expect: 종류 | IRI 일부 | 메시지 일부' 주석으로 적는다.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--prefix", help="접두사 (소문자 영문·숫자). 예시: acme")
    ap.add_argument("--ns", help="네임스페이스 IRI ('#' 또는 '/'로 끝남). 예시: http://example.org/acme#")
    ap.add_argument("--name", help="표시 이름. 예시: 애크미")
    ap.add_argument("--profile", action="append", default=[], choices=PROFILES)
    ap.add_argument("--date", default=datetime.date.today().isoformat(), help="초기 출처 문서 기준일 (기본: 오늘)")
    ap.add_argument("--scripts-only", action="store_true", help="기존 폴더의 스크립트만 갱신")
    ap.add_argument("--force", action="store_true", help="--scripts-only에서 기존 파일 덮어쓰기")
    ap.add_argument("--no-check", action="store_true", help="생성 후 점검을 건너뛴다")
    ap.add_argument("--link", action="store_true", help="공급 스크립트를 템플릿 원본 심링크로 둔다")
    a = ap.parse_args()
    target = os.path.abspath(a.target)
    profiles = list(dict.fromkeys(a.profile))

    if a.scripts_only:
        scripts_only(target, profiles, a.force, a.link)
        return

    if not (a.prefix and a.ns and a.name):
        ap.error("--prefix, --ns, --name 이 모두 필요하다 (값은 사용자에게 묻고 정한다)")
    if not re.fullmatch(r"[a-z][a-z0-9]*", a.prefix):
        ap.error("--prefix 는 소문자 영문으로 시작하는 영문·숫자여야 한다")
    if not re.fullmatch(r"https?://\S+[#/]", a.ns):
        ap.error("--ns 는 http(s) IRI이고 '#' 또는 '/'로 끝나야 한다")
    datetime.date.fromisoformat(a.date)
    if os.path.exists(target) and os.listdir(target):
        sys.exit(f"{target} 가 비어 있지 않다. 새 폴더를 지정하거나, 스크립트만 갱신하려면 --scripts-only 를 쓴다.")

    values = {"PREFIX": a.prefix, "NS": a.ns, "NS_BASE": a.ns.rstrip("#/"), "NAME": a.name,
              "DATE": a.date, "DATE_COMPACT": a.date.replace("-", "")}
    frags = fragments(profiles)
    written = []
    for p in ("core", *profiles):
        written += copy_tree(os.path.join(TEMPLATE, p), target, values, frags)
    if a.link:
        for p, rel in supplied(profiles):
            install(p, rel, target, link=True)
    print(f"만듦: {target} (파일 {len(written)}개, 프로필: {', '.join(profiles) or '코어만'}"
          f"{', 공급 스크립트는 ' + TEMPLATE + ' 심링크' if a.link else ''})")
    if not a.no_check and not check(target):
        sys.exit(1)


if __name__ == "__main__":
    main()
