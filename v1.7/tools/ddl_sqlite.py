"""v1.0 설계서의 MySQL 8.0 DDL → sqlite DDL 변환 (팀 지침 2026-12-02 6절: MySQL 미사용).

저장소 구분 (팀 지침):
- 기존 JSON 파일 유지 → DDL 에서 빼고, 이 표를 가리키던 외래키는 논리 참조 주석으로 남긴다
- 기존 events.db(sqlite) 유지 → events·alerts 테이블은 FMS 코드가 만든다. 여기서는 빼고 대응만 적는다
- 신규 데이터(사용자·미션·재고·예약·로드맵·실험·AI 기록) → sqlite 테이블로 만든다 (이 파일의 출력)

변환 규칙: AUTO_INCREMENT 단일 PK → INTEGER PRIMARY KEY AUTOINCREMENT, ENUM → TEXT + CHECK,
TINYINT(1)/TINYINT/SMALLINT/INT/BIGINT → INTEGER, DOUBLE → REAL, VARCHAR(n)/JSON → TEXT,
DATETIME(3) → TEXT(ISO 8601, 밀리초), CURRENT_TIMESTAMP(3) → strftime(), ON UPDATE 제거(앱이 갱신),
KEY/INDEX → CREATE INDEX, ENGINE·CHARSET 제거. 결과는 sqlite3 로 실제 실행해 검증한다.
"""
import re
import sqlite3
import sys

# 기존 JSON 파일로 유지 (fms_server/README.md "저장 구조")
JSON_TABLES = {
    "site": "sites/{site_id}/site.json",
    "map": "sites/{site_id}/maps/{map_id}/map.json",
    "map_version": "sites/{site_id}/maps/{map_id}/{version}/",
    "location": "sites/{site_id}/locations.json",
    "robot": "sites/{site_id}/site.json (로봇 배정)",
    "job": "sites/{site_id}/jobs.json",
}
# 기존 events.db 로 유지 (fms_server/events.py, alerts.py)
EVENTS_TABLES = {
    "event_log": "events.db events",
    "alert": "events.db alerts",
    "job_history": "events.db events (job.* 이벤트)",
}
NOW = "(strftime('%Y-%m-%d %H:%M:%f','now'))"


def split_tables(src: str):
    return re.findall(r"CREATE TABLE (\w+) \((.*?)\n\) ENGINE=InnoDB;", src, re.S)


def convert_table(name: str, body: str):
    lines = [l.strip().rstrip(",") for l in body.strip().split("\n") if l.strip()]
    pk = next((l for l in lines if l.startswith("PRIMARY KEY")), None)
    pk_cols = re.findall(r"\w+", pk[len("PRIMARY KEY"):]) if pk else []
    cols, cons, idx, notes = [], [], [], []
    for l in lines:
        if l.startswith("PRIMARY KEY"):
            continue
        m = re.match(r"(UNIQUE )?(?:KEY|INDEX) (\w+) \((.*)\)$", l)
        if m:
            uniq, iname, icols = m.groups()
            if uniq:
                cons.append(f"CONSTRAINT {iname} UNIQUE ({icols})")
            else:
                idx.append(f"CREATE INDEX {iname} ON {name} ({icols});")
            continue
        m = re.match(r"CONSTRAINT (\w+) FOREIGN KEY \((.*?)\) REFERENCES (\w+)\((.*?)\)(.*)$", l)
        if m:
            cname, fcols, rtab, rcols, rest = m.groups()
            if rtab in JSON_TABLES or rtab in EVENTS_TABLES:
                where = JSON_TABLES.get(rtab) or EVENTS_TABLES[rtab]
                notes.append(f"-- 논리 참조: ({fcols}) → {rtab}({rcols}) — {where}")
            else:
                cons.append(f"CONSTRAINT {cname} FOREIGN KEY ({fcols}) REFERENCES {rtab}({rcols}){rest}")
            continue
        if l.startswith("CONSTRAINT"):
            cons.append(l)
            continue
        # 컬럼
        m = re.match(r"(\w+)\s+(.*)$", l)
        col, rest = m.groups()
        check = ""
        em = re.search(r"ENUM\((.*?)\)", rest)
        if em:
            check = f" CHECK ({col} IN ({em.group(1)}))"
            rest = rest.replace(em.group(0), "TEXT")
        rest = re.sub(r"\bTINYINT\(1\)|\bTINYINT\b|\bSMALLINT\b|\bBIGINT\b|\bINT\b", "INTEGER", rest)
        rest = re.sub(r"\bDOUBLE\b", "REAL", rest)
        rest = re.sub(r"\bVARCHAR\(\d+\)|\bJSON\b|\bDATETIME\(3\)|\bDATETIME\b", "TEXT", rest)
        rest = re.sub(r"\s*ON UPDATE CURRENT_TIMESTAMP\(3\)", "", rest)
        rest = rest.replace("DEFAULT CURRENT_TIMESTAMP(3)", f"DEFAULT {NOW}")
        rest = re.sub(r"DEFAULT ([A-Za-z_][\w.]*\.\w+)", r"DEFAULT '\1'", rest)  # v1.0 의 따옴표 빠진 기본값(grid.png)
        if "AUTO_INCREMENT" in rest:
            rest = rest.replace(" NOT NULL AUTO_INCREMENT", "").replace(" AUTO_INCREMENT", "")
            if pk_cols == [col]:
                rest = "INTEGER PRIMARY KEY AUTOINCREMENT"
                pk_cols = []
        cols.append(f"{col:<22} {rest}{check}")
    if pk_cols:
        cons.insert(0, f"PRIMARY KEY ({', '.join(pk_cols)})")
    out = [f"CREATE TABLE {name} ("]
    items = cols + cons
    out += [f"  {x}," for x in items[:-1]] + [f"  {items[-1]}"]
    out.append(");")
    return "\n".join(notes + out + idx)


def convert(src: str) -> str:
    head = [
        "-- WAYPOINT FMS schema v1.7 (sqlite 3) — Data.sql",
        "-- 팀 지침(2026-12-02) 6절: MySQL 로 옮기지 않는다. 기존 JSON 파일 + events.db 는 유지하고",
        "-- 신규 데이터(사용자·미션·재고·예약·로드맵·실험·AI 기록)만 이 스키마로 만든다.",
        "-- v1.0 설계서의 MySQL DDL 을 tools/ddl_sqlite.py 로 변환했다. 파일 위치·연결 방식은 INF-01 에서 정한다.",
        "--",
        "-- 이 파일에 없는 v1.0 테이블:",
    ]
    for t, w in {**JSON_TABLES, **EVENTS_TABLES}.items():
        head.append(f"--   {t:<14} → {w}")
    head += ["", "PRAGMA foreign_keys = ON;", ""]
    body = []
    for name, tbody in split_tables(src):
        if name in JSON_TABLES or name in EVENTS_TABLES:
            continue
        body.append(convert_table(name, tbody))
    ins = re.search(r"INSERT INTO user.*?;", src, re.S).group(0)
    return "\n".join(head) + "\n\n".join(body) + "\n\n" + ins + "\n"


def validate(sql: str):
    db = sqlite3.connect(":memory:")
    db.executescript(sql)
    names = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    db.execute("PRAGMA foreign_key_check")
    return names


if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf-8").read()
    sql = convert(src)
    tables = validate(sql)
    open(sys.argv[2], "w", encoding="utf-8").write(sql)
    print(len(tables), "tables:", " ".join(tables))
