#!/usr/bin/env python
"""기능-코드-테스트 매핑 도구 (표준 라이브러리만 쓴다. Django를 import하지 않는다).

원본 데이터: notes/feature_map.json (사람이 고친다)
생성물:     notes/FEATURE_MAP.md   (`render`가 쓴다. 직접 고치지 않는다)
설계:       MAPPING_DESIGN.md

명령 (저장소 루트에서):
  python tests/featuremap.py check                  매핑 점검. 공백(G-xx)을 보고한다
  python tests/featuremap.py impact [--base REF]    git diff로 바뀐 파일 → 영향 기능 → 실행할 테스트
  python tests/featuremap.py impact --files a b      파일 목록을 직접 준다
  python tests/featuremap.py show F-BLOG-003         기능 하나의 코드 · 테스트
  python tests/featuremap.py sync                    tests/cases/catalog.py → feature_map.json의 tests 칸을 다시 쓴다
  python tests/featuremap.py render                  notes/FEATURE_MAP.md를 다시 쓴다

종료 코드: 0 정상 · 1 공백 있음(check) · 2 사용 오류
"""
import argparse
import ast
import fnmatch
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP_PATH = ROOT / "notes" / "feature_map.json"
MD_PATH = ROOT / "notes" / "FEATURE_MAP.md"
CHECKLIST_PATH = ROOT / "FEATURE_CHECKLIST.md"
TEMPLATE_DIR = "bakerydemo/templates/"
F_RE = re.compile(r"^F-([A-Z]+)-(\d{3})$")
T_RE = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")
TESTS_RE = re.compile(r"^tests/(?:test_|cases/)([a-z]+)\.py$")
GAP_TITLES = {
    "G-01": "매핑에도 규칙에도 없는 파일 (영향 확정 불가 → 전체 실행)",
    "G-02": "기능에 묶인 파일이 삭제 · 이동됨 (매핑 갱신 필요)",
    "G-03": "테스트가 없는 기능",
    "G-04": "존재하지 않는 기능을 가리키는 테스트",
    "G-05": "기능의 코드 경로가 존재하지 않음",
    "G-06": "정적으로 풀 수 없는 템플릿 참조 (변수로 include/extends)",
    "G-07": "코드가 비어 있는 기능",
    "G-08": "새 파일이 어느 기능에도 묶이지 않음",
    "G-09": "ID 형식 위반 · 중복 · 삭제된 ID 재사용",
    "G-10": "테스트 파일이 존재하지 않음",
    "G-11": "notes/FEATURE_MAP.md가 원본과 다름 (render 필요)",
    "G-12": "체크리스트와 매핑의 기능 목록 · 이름 불일치",
    "G-13": "화면 템플릿을 쓰는 모델이 있는데 그 템플릿이 어느 기능에도 없음",
}


# ---------------------------------------------------------------- 입출력
def git(*args):
    r = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else ""


def load_map():
    return json.loads(MAP_PATH.read_text(encoding="utf-8"))


def tracked_files():
    names = git("ls-files").splitlines() + git("ls-files", "--others", "--exclude-standard").splitlines()
    return sorted(set(n for n in names if n))


def is_glob(p):
    return any(c in p for c in "*?[")


def expand(entries, files):
    """code 항목(경로 또는 glob)을 실제 파일 목록으로. (찾은 파일, 못 찾은 항목)"""
    found, missing = set(), []
    for e in entries:
        if is_glob(e):
            hit = [f for f in files if fnmatch.fnmatch(f, e)]
            (found.update(hit) if hit else missing.append(e))
        elif (ROOT / e).exists():
            found.add(e)
        else:
            missing.append(e)
    return found, missing


# ---------------------------------------------------------------- 의존성 (간접 코드는 자동으로 푼다)
_dep_cache = {}


def _module_file(mod):
    if not mod or not mod.startswith("bakerydemo"):
        return None
    base = mod.replace(".", "/")
    if (ROOT / (base + ".py")).exists():
        return base + ".py"
    return None  # 패키지(__init__)는 공용 규칙이 맡는다


def deps(path):
    """파일 하나가 직접 기대는 파일들과, 풀 수 없는 참조 목록."""
    if path in _dep_cache:
        return _dep_cache[path]
    out, unresolved = set(), []
    p = ROOT / path
    if not p.exists():
        _dep_cache[path] = (out, unresolved)
        return _dep_cache[path]
    text = p.read_text(encoding="utf-8", errors="replace")
    if path.endswith(".py"):
        try:
            tree = ast.parse(text)
        except SyntaxError:
            unresolved.append(f"{path}: 파싱 실패")
            tree = None
        pkg = path.rsplit("/", 1)[0].replace("/", ".") if "/" in path else ""
        for n in (ast.walk(tree) if tree else []):
            if isinstance(n, ast.Import):
                mods = [a.name for a in n.names]
            elif isinstance(n, ast.ImportFrom):
                if n.level:
                    parts = pkg.split(".")
                    parts = parts[:len(parts) - (n.level - 1)]
                    mod = ".".join(parts + ([n.module] if n.module else []))
                else:
                    mod = n.module or ""
                mods = [mod] + [f"{mod}.{a.name}" for a in n.names]
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.endswith(".html"):
                t = TEMPLATE_DIR + n.value
                if (ROOT / t).exists():
                    out.add(t)
                continue
            else:
                continue
            for m in mods:
                f = _module_file(m)
                if f:
                    out.add(f)
    elif path.endswith(".html"):
        for m in re.finditer(r"\{%\s*(?:extends|include)\s+(['\"])([^'\"]+)\1", text):
            t = TEMPLATE_DIR + m.group(2)
            if (ROOT / t).exists():
                out.add(t)
        for m in re.finditer(r"\{%\s*(?:extends|include)\s+(?!['\"])([^%]+?)\s*%\}", text):
            unresolved.append(f"{path}: 동적 참조 `{m.group(1)}`")
        for m in re.finditer(r"\{%\s*load\s+([^%]+?)\s*%\}", text):
            names = m.group(1).split(" from ")[0].split()
            for name in names:
                for f in ROOT.glob(f"bakerydemo/*/templatetags/{name}.py"):
                    out.add(f.relative_to(ROOT).as_posix())
    out.discard(path)
    _dep_cache[path] = (out, unresolved)
    return _dep_cache[path]


def closure(files):
    seen, stack, unresolved = set(), list(files), []
    while stack:
        f = stack.pop()
        if f in seen:
            continue
        seen.add(f)
        d, u = deps(f)
        unresolved += u
        stack.extend(d - seen)
    return seen, unresolved


# ---------------------------------------------------------------- 인덱스
class Index:
    def __init__(self, data):
        self.data = data
        self.files = tracked_files()
        self.features = data["features"]
        self.active = {k: v for k, v in self.features.items() if v.get("status", "active") == "active"}
        self.direct, self.missing, self.closure, self.unresolved = {}, {}, {}, []
        for fid, f in self.features.items():
            found, miss = expand(f.get("code", []), self.files)
            self.direct[fid], self.missing[fid] = found, miss
            c, u = (set(found), []) if f.get("follow") is False else closure(found)
            self.closure[fid] = c
            self.unresolved += u
        self.reverse = defaultdict(set)  # 파일 → 기능 (간접 포함)
        for fid in self.active:
            for f in self.closure[fid]:
                self.reverse[f].add(fid)
        n = max(len(self.active), 1)
        self.shell = {f for f, s in self.reverse.items() if len(s) / n >= data["rules"]["all_threshold"]}
        self.tests = data.get("tests", {})
        self.tests_of = defaultdict(set)  # 기능 → 테스트 ID
        for tid, t in self.tests.items():
            if t.get("status", "active") == "active":
                for fid in t["features"]:
                    self.tests_of[fid].add(tid)

    def rule_for(self, path):
        for r in self.data["rules"]["ordered"]:
            if fnmatch.fnmatch(path, r["glob"]):
                return r
        return None


# ---------------------------------------------------------------- 변경 파일 → 영향
def changed_files(base):
    """(상태, 경로) 목록. 이름이 바뀐 파일은 옛 경로(D)와 새 경로(A) 둘 다."""
    rows = []
    for line in git("diff", "--name-status", "-M", base).splitlines():
        parts = line.split("\t")
        st = parts[0][0]
        if st == "R" and len(parts) >= 3:
            rows += [("D", parts[1]), ("A", parts[2])]
        elif len(parts) >= 2:
            rows.append((st, parts[1]))
    tracked = {p for _, p in rows}
    for p in git("ls-files", "--others", "--exclude-standard").splitlines():
        if p and p not in tracked:
            rows.append(("A", p))
    return rows


def impact(idx, rows):
    res = {"features": set(), "labels": set(), "all": [], "ignored": [], "gaps": [], "domains": set()}
    n = max(len(idx.active), 1)
    thr = idx.data["rules"]["all_threshold"]
    for st, path in rows:
        rule = idx.rule_for(path)
        m = TESTS_RE.match(path)
        if rule and rule["action"] == "ignore":
            res["ignored"].append((path, rule["reason"]))
        elif rule and rule["action"] == "all":
            res["all"].append(f"{path} — {rule['reason']}")
        elif m:
            res["domains"].add(m.group(1))
        elif st == "D" and any(fnmatch.fnmatch(path, e) for f in idx.active.values() for e in f.get("code", [])):
            fs = {k for k, f in idx.active.items() if any(fnmatch.fnmatch(path, e) for e in f.get("code", []))}
            res["features"] |= fs
            res["gaps"].append(("G-02", f"{path} (기능 {', '.join(sorted(fs))}의 코드 목록 갱신 필요)"))
        elif path in idx.reverse:
            fs = idx.reverse[path]
            res["features"] |= fs
            if len(fs) / n >= thr:
                res["all"].append(f"{path} — 공용 파일 (기능 {len(fs)}/{n}개가 실행)")
        else:
            res["all"].append(f"{path} — 매핑에 없는 파일 (영향 확정 불가)")
            res["gaps"].append(("G-08" if st == "A" else "G-01", path))
    for fid in sorted(res["features"]):
        tids = idx.tests_of.get(fid, set())
        if not tids:
            res["gaps"].append(("G-03", fid))
        for tid in tids:
            res["labels"].add(idx.tests[tid]["label"])
    for d in res["domains"]:
        res["labels"].add(f"tests.test_{d}")
    if not res["all"] and not res["labels"] and res["features"]:
        res["all"].append("선별할 테스트가 없다 (영향 기능에 테스트가 없음)")
    return res


def print_impact(idx, res, rows, as_json):
    mode = "전체" if res["all"] else ("선별" if res["labels"] else "없음")
    if as_json:
        print(json.dumps({"mode": mode, "features": sorted(res["features"]), "labels": sorted(res["labels"]),
                          "all_reasons": res["all"], "gaps": res["gaps"]}, ensure_ascii=False, indent=2))
        return
    print(f"변경 파일 {len(rows)}개")
    for st, p in rows:
        print(f"  {st} {p}")
    print(f"\n[범위] {mode}" + (" 실행" if mode != "없음" else " — 실행할 테스트가 없다(문서·설정만 바뀜)"))
    for r in res["all"]:
        print(f"  전체 사유: {r}")
    if res["features"]:
        print(f"영향 기능 {len(res['features'])}개: " + ", ".join(sorted(res["features"])))
    if res["ignored"]:
        print("영향 없음으로 분류(규칙):")
        for p, why in res["ignored"]:
            print(f"  {p} — {why}")
    if mode == "선별":
        print("실행 명령:")
        print("  .\\.venv312\\Scripts\\python.exe manage.py test " + " ".join(sorted(res["labels"])))
    elif mode == "전체":
        print("실행 명령:")
        print("  .\\.venv312\\Scripts\\python.exe manage.py test")
    print("병합 전에는 늘 전체 회귀 테스트를 돌린다.")
    for code, what in sorted(set(res["gaps"])):
        print(f"[누락] {code} {GAP_TITLES[code]}: {what}")


# ---------------------------------------------------------------- 점검
def checklist_features():
    out = {}
    if CHECKLIST_PATH.exists():
        for m in re.finditer(r"^### (F-[A-Z]+-\d{3}) (.+)$", CHECKLIST_PATH.read_text(encoding="utf-8"), re.M):
            out[m.group(1)] = m.group(2).strip()
    return out


def check(idx):
    gaps = []
    data = idx.data
    domains = set(data["domains"])
    retired = set(data.get("retired_ids", {}).get("features", [])) | set(data.get("retired_ids", {}).get("tests", []))
    for fid, f in idx.features.items():
        m = F_RE.match(fid)
        if not m or m.group(1) not in domains:
            gaps.append(("G-09", f"기능 ID 형식/DOMAIN: {fid}"))
        if fid in retired:
            gaps.append(("G-09", f"삭제된 ID 재사용: {fid}"))
        if not f.get("code"):
            gaps.append(("G-07", fid))
        for miss in idx.missing[fid]:
            gaps.append(("G-05", f"{fid} → {miss}"))
    for tid, t in idx.tests.items():
        m = T_RE.match(tid)
        if not m or m.group(1) not in domains:
            gaps.append(("G-09", f"테스트 ID 형식/DOMAIN: {tid}"))
        if tid in retired:
            gaps.append(("G-09", f"삭제된 ID 재사용: {tid}"))
        for fid in t["features"]:
            if fid not in idx.features:
                gaps.append(("G-04", f"{tid} → {fid}"))
        if not (ROOT / t["file"]).exists():
            gaps.append(("G-10", f"{tid} → {t['file']}"))
    for fid in idx.active:
        if not idx.tests_of.get(fid):
            gaps.append(("G-03", fid))
    ck = checklist_features()
    for fid in sorted(set(ck) | set(idx.features)):
        if fid not in idx.features:
            gaps.append(("G-12", f"체크리스트에만 있음: {fid}"))
        elif ck and fid not in ck and idx.features[fid].get("status", "active") == "active":
            gaps.append(("G-12", f"매핑에만 있음: {fid}"))
        elif ck and ck[fid] != idx.features[fid]["name"]:
            gaps.append(("G-12", f"이름 다름: {fid} 「{ck[fid]}」 ≠ 「{idx.features[fid]['name']}」"))
    for f in idx.files:  # 모든 추적 파일은 규칙이나 기능 중 하나에 속해야 한다
        if idx.rule_for(f) or TESTS_RE.match(f) or f in idx.reverse:
            continue
        gaps.append(("G-01", f))
    for u in sorted(set(idx.unresolved)):
        gaps.append(("G-06", u))
    covered = set().union(*idx.closure.values()) if idx.closure else set()
    for f in idx.files:  # 화면 템플릿을 쓰는 모델
        mm = re.match(r"bakerydemo/(\w+)/models\.py$", f)
        if not mm:
            continue
        tree = ast.parse((ROOT / f).read_text(encoding="utf-8"))
        for c in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
            if c.name.endswith("Page"):
                snake = re.sub(r"(?<!^)(?=[A-Z])", "_", c.name).lower()
                for suffix in ("", "_landing"):
                    t = f"{TEMPLATE_DIR}{mm.group(1)}/{snake}{suffix}.html"
                    if (ROOT / t).exists() and t not in covered:
                        gaps.append(("G-13", f"{c.name} → {t}"))
    if MD_PATH.exists() and MD_PATH.read_text(encoding="utf-8") != render_text(idx):
        gaps.append(("G-11", str(MD_PATH.relative_to(ROOT).as_posix())))
    elif not MD_PATH.exists():
        gaps.append(("G-11", "notes/FEATURE_MAP.md 없음"))
    return sorted(set(gaps))


def print_check(idx, gaps):
    print(f"기능 {len(idx.features)}개(활성 {len(idx.active)}) · 테스트 {len(idx.tests)}개 · 추적 파일 {len(idx.files)}개 · 공용 파일 {len(idx.shell)}개")
    by = defaultdict(list)
    for code, what in gaps:
        by[code].append(what)
    if not gaps:
        print("공백 없음")
        return
    for code in sorted(by):
        items = by[code]
        print(f"[{code}] {GAP_TITLES[code]} — {len(items)}건")
        for w in items[:8]:
            print(f"    {w}")
        if len(items) > 8:
            print(f"    … 외 {len(items) - 8}건")


# ---------------------------------------------------------------- 생성물
def render_text(idx):
    d, fs = idx.data, idx.features
    L = []
    L.append("# 기능–코드–테스트 매핑 (FEATURE_MAP)\n")
    L.append("> **자동 생성 파일이다. 직접 고치지 않는다.** 원본은 `notes/feature_map.json`, 다시 쓰는 명령은 `python tests/featuremap.py render`, 설계는 `MAPPING_DESIGN.md`.\n")
    L.append(f"원본 갱신일: {d['updated']}\n")
    tests_n = len([t for t in idx.tests.values() if t.get("status", "active") == "active"])
    L.append("## 1. 현황\n")
    L.append("| 항목 | 값 |\n|---|---|")
    L.append(f"| 기능(활성) | {len(idx.active)}개 |")
    L.append(f"| 테스트(활성) | {tests_n}개 |")
    L.append(f"| 테스트가 있는 기능 | {len([f for f in idx.active if idx.tests_of.get(f)])}개 |")
    L.append(f"| 공용 파일(기능의 {int(d['rules']['all_threshold'] * 100)}% 이상이 실행) | {len(idx.shell)}개 → 바뀌면 전체 실행 |")
    L.append("")
    L.append("## 2. 기능 → 코드 · 테스트\n")
    L.append("- **직접 코드**: 사람이 적은 파일(기능을 구현하는 곳). **간접 코드**: 직접 코드가 import · include · extends · load · 템플릿 이름 문자열로 기대는 파일을 자동으로 푼 것(공용 파일 제외).")
    L.append("- ★ = 이관에서 판이 바뀌면 깨지기 쉬운 기능.\n")
    for dom in d["domains"]:
        ids = sorted(f for f in fs if fs[f]["domain"] == dom)
        if not ids:
            continue
        L.append(f"### {dom} — {d['domains'][dom]}\n")
        L.append("| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |\n|---|---|---|---|---|---|")
        for fid in ids:
            f = fs[fid]
            direct = sorted(idx.direct[fid])
            indirect = sorted(idx.closure[fid] - idx.direct[fid] - idx.shell)
            tids = sorted(idx.tests_of.get(fid, []))
            L.append("| {} | {} | {} | {} | {} | {} |".format(
                fid, f["name"], "★" if f.get("star") else "",
                "<br>".join(f"`{p}`" for p in direct) or "—",
                "<br>".join(f"`{p}`" for p in indirect) or "—",
                "<br>".join(tids) or f"(예정 `{f.get('planned_module', '')}`)"))
        L.append("")
    L.append("## 3. 코드 → 기능 (역색인)\n")
    L.append("공용 파일은 여기에 적지 않는다(4절). 간접으로 닿는 기능까지 포함한다.\n")
    L.append("| 코드 | 기능 |\n|---|---|")
    for p in sorted(idx.reverse):
        if p in idx.shell:
            continue
        L.append(f"| `{p}` | {', '.join(sorted(idx.reverse[p]))} |")
    L.append("")
    L.append("## 4. 전체 실행 · 영향 없음 규칙\n")
    L.append("### 4-1. 공용 파일 (바뀌면 전체 실행)\n")
    L.append("| 파일 | 실행하는 기능 수 |\n|---|---|")
    for p in sorted(idx.shell):
        L.append(f"| `{p}` | {len(idx.reverse[p])} |")
    L.append("")
    L.append("### 4-2. 규칙 (위에서 아래로 처음 맞는 것)\n")
    L.append("| 패턴 | 동작 | 이유 |\n|---|---|---|")
    for r in d["rules"]["ordered"]:
        L.append(f"| `{r['glob']}` | {'전체 실행' if r['action'] == 'all' else '영향 없음'} | {r['reason']} |")
    L.append("")
    L.append("## 5. 규칙으로 분류되지 않은 파일\n")
    left = [f for f in idx.files if not idx.rule_for(f) and not TESTS_RE.match(f) and f not in idx.reverse]
    L.append("\n".join(f"- `{f}`" for f in left) if left else "없음 (모든 추적 파일이 기능 또는 규칙에 속한다)")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------- 진입점
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("render")
    sub.add_parser("sync")
    p = sub.add_parser("impact")
    p.add_argument("--base", default="HEAD")
    p.add_argument("--files", nargs="*")
    p.add_argument("--json", action="store_true")
    s = sub.add_parser("show")
    s.add_argument("feature")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "sync":
        sys.path.insert(0, str(ROOT))
        from tests.cases.catalog import ALL
        data = load_map()
        data["tests"] = {c.test_id: {"features": list(c.features), "file": f"tests/test_{c.domain}.py",
                                     "label": f"tests.test_{c.domain}", "kind": c.kind, "status": "active"}
                         for cases in ALL.values() for c in cases}
        data["updated"] = __import__("datetime").date.today().isoformat()
        MAP_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"테스트 {len(data['tests'])}개를 feature_map.json에 썼다")
        return 0
    idx = Index(load_map())
    if a.cmd == "check":
        gaps = check(idx)
        print_check(idx, gaps)
        return 1 if gaps else 0
    if a.cmd == "render":
        MD_PATH.write_text(render_text(idx), encoding="utf-8", newline="\n")
        print(f"썼다: {MD_PATH.relative_to(ROOT).as_posix()}")
        return 0
    if a.cmd == "show":
        f = idx.features.get(a.feature)
        if not f:
            print(f"없는 기능: {a.feature}")
            return 2
        print(json.dumps({"id": a.feature, **f, "direct": sorted(idx.direct[a.feature]),
                          "indirect": sorted(idx.closure[a.feature] - idx.direct[a.feature]),
                          "tests": sorted(idx.tests_of.get(a.feature, []))}, ensure_ascii=False, indent=2))
        return 0
    rows = [("M", f) for f in a.files] if a.files else changed_files(a.base)
    print_impact(idx, impact(idx, rows), rows, a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
