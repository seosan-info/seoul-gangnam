# -*- coding: utf-8 -*-
"""data/site.js 분할 — 파일 하나가 2MB 를 넘지 않게 나눈다.

2026-12-14: data/site.js 가 6.78MB 로 커지자 Googlebot 이 2MB(1,000,000 대략) 근처에서
잘라 읽어 뒤쪽 데이터(할인·버스·동별)를 못 보는 문제가 생겼다. 그래서

  · places 6,063곳  → data/places-1.js … data/places-N.js  (window.SITE_PLACES_N = [...])
  · 나머지(kids·parks·events·deals·bus·meta) → data/site.js (window.SITE_DATA)

로 나누고, index.html 이 분할 파일을 순서대로 불러 `window.SITE_DATA.places` 로 합친다.
파일마다 1.6MB 를 넘지 않게(권장) 맞춘다.

쓰는 곳
  · build/assemble.py  — DATA 조립 뒤 자동으로 이 함수를 부른다
  · 단독 실행          — 지금 있는 data/site.js 를 읽어 그 자리에서 다시 나눈다
        python3 build/split_parts.py [--repo <사이트 폴더>] [--target 1400000]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

LIMIT = 1_600_000        # 넘으면 안 되는 크기(Googlebot 2MB 절단 여유)
TARGET = 1_400_000       # 한 파일 목표 크기

HEADER = """/* 강남구 생활정보 — 곳 데이터 {idx}/{n} (build/split_parts.py 자동 생성, 직접 고치지 말 것)
   data/site.js 한 파일이 6.8MB 로 커져 검색로봇이 중간에서 끊어 읽던 문제로 나눈 파일입니다.
   index.html 이 순서대로 불러 window.SITE_DATA.places 로 합칩니다. */
"""


def dump_json(v) -> str:
    """assemble.py 와 같은 규칙으로 직렬화한다(사이트의 기존 표기와 동일)."""
    return json.dumps(v, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _scan_object(src: str, start: int) -> int:
    """start('{' 위치)에서 시작하는 JSON 오브젝트의 끝 위치를 돌려준다."""
    depth, instr, esc = 0, False, False
    for j in range(start, len(src)):
        c = src[j]
        if instr:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                instr = False
            continue
        if c == '"':
            instr = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("JSON 오브젝트 끝을 찾지 못했습니다")


def load_site_js(path: Path) -> dict:
    js = path.read_text(encoding="utf-8")
    i = js.index("{", js.index("SITE_DATA"))
    return json.loads(js[i : _scan_object(js, i) + 1])


def _chunk(blobs: list[str], target: int) -> list[list[str]]:
    """항목 문자열을 앞에서부터 채워 target 바이트 안쪽으로 묶는다."""
    out: list[list[str]] = []
    cur: list[str] = []
    size = 0
    for b in blobs:
        n = len(b.encode("utf-8")) + 1  # 구분 쉼표
        if cur and size + n > target:
            out.append(cur)
            cur, size = [], 0
        cur.append(b)
        size += n
    if cur:
        out.append(cur)
    return out


def write_parts(data_dir: Path, data: dict, target: int = TARGET) -> list[tuple[str, int, int]]:
    """data_dir 에 분할 파일을 쓴다. [(파일명, 바이트, 항목 수)] 를 돌려준다."""
    data_dir.mkdir(parents=True, exist_ok=True)
    places = data.get("places") or []
    blobs = [dump_json(p) for p in places]
    groups = _chunk(blobs, target)
    n = len(groups)

    # 이전 실행에서 남은 곳 파일 정리(개수가 줄었을 때)
    for old in data_dir.glob("places-*.js"):
        m = re.fullmatch(r"places-(\d+)\.js", old.name)
        if m and int(m.group(1)) > n:
            old.unlink()

    written: list[tuple[str, int, int]] = []
    for idx, group in enumerate(groups, 1):
        name = f"places-{idx}.js"
        body = HEADER.format(idx=idx, n=n) + f"window.SITE_PLACES_{idx} = [\n" + ",\n".join(group) + "\n];\n"
        f = data_dir / name
        f.write_text(body, encoding="utf-8")
        written.append((name, f.stat().st_size, len(group)))

    rest = {k: v for k, v in data.items() if k != "places"}
    site = (
        "/* 강남구 생활정보 — data/site.js (build/split_parts.py 자동 생성, 직접 고치지 말 것)\n"
        "   places(6,063곳)는 data/places-1.js … data/places-N.js 로 나뉘어 있고,\n"
        "   이 파일에는 kids·parks·events·deals·bus·meta 만 담습니다.\n"
        "   index.html 이 window.SITE_DATA.places = 분할 배열 을 합쳐 DATA 로 씁니다. */\n"
        "window.SITE_DATA = " + dump_json(rest) + ";\n"
    )
    f = data_dir / "site.js"
    f.write_text(site, encoding="utf-8")
    written.append(("site.js", f.stat().st_size, sum(len(v) for v in rest.values() if isinstance(v, list))))
    return written


def _merge_line(n: int) -> str:
    parts = ", ".join(f"window.SITE_PLACES_{i} || []" for i in range(1, n + 1))
    return (
        f"window.SITE_DATA.places = [].concat({parts});\n"
        "const DATA = window.SITE_DATA;"
    )


def patch_page(path: Path, n: int) -> bool:
    """index.html·index.template.html 의 script 태그와 합치는 줄을 분할 개수에 맞춘다."""
    if not path.is_file():
        return False
    src = path.read_text(encoding="utf-8")
    tags = '\n'.join(f'<script src="./data/places-{i}.js"></script>' for i in range(1, n + 1))
    # 1) data/site.js 뒤에 곳 파일 태그를 붙인다(이미 있으면 다시 만든다)
    src = re.sub(r'(<script src="\./data/site\.js"></script>)(?:\n<script src="\./data/places-\d+\.js"></script>)*',
                 lambda m: m.group(1) + "\n" + tags, src, count=1)
    # 2) DATA 를 합쳐 쓰는 줄
    src = re.sub(r"(?:window\.SITE_DATA\.places = \[\][^\n]*\n)?const DATA = window\.SITE_DATA;;?",
                 _merge_line(n), src, count=1)
    path.write_text(src, encoding="utf-8")
    return True


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--target", type=int, default=TARGET)
    args = ap.parse_args()
    repo = Path(args.repo).resolve()
    data = load_site_js(repo / "data" / "site.js")
    written = write_parts(repo / "data", data, args.target)
    n = len([w for w in written if w[0].startswith("places-")])
    for name in ("index.html", "index.template.html"):
        patch_page(repo / name, n)
    for name, size, cnt in written:
        flag = "OK " if size <= LIMIT else "BIG"
        print(f"[{flag}] data/{name:<12} {size:>9,} bytes  {cnt:>5,}건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
