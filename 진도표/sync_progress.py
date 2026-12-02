"""구현 진도표(12/2) → 팀 지침(2026-12-02)·설계서 v1.7 동기화.

사용: python sync_progress.py 원본.xlsx 출력.xlsx   (openpyxl 필요)
바꾸는 것: 기준 문서 표기, INF-01(sqlite)·INF-02(React 보류) 행, 트래픽 전략 비고,
현황요약 역할 설명, 완성계획의 결정 사항, 남은작업 시트의 상태·비고(구현진도표 12/2 값으로).
"""
import sys
import openpyxl

src, dst = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
ws = wb["구현진도표"]

ws["I3"] = "설계서 v1.7 (2026-12-02, 요구 ID = v1.0) · 팀 지침 2026-12-02 · 구현 상태 2026-12-02"
ws["A4"] = ws["A4"].value.replace("구현담당은 설계서 v1.0 의 개발담당이다.",
                                  "구현담당은 설계서 v1.0(=v1.7) 의 개발담당이다. 작업 단위는 GitHub 보드 projects/3 의 Task 이슈.")

rows = {ws.cell(r, 3).value: r for r in range(8, 149) if ws.cell(r, 3).value}


def note_append(rid, text):
    c = ws.cell(rows[rid], 18)
    c.value = (c.value + "\n" if c.value else "") + text


# INF-01: MySQL 이전 → sqlite 스키마
r = rows["INF-01"]
ws.cell(r, 2).value = "신규 데이터 sqlite 스키마·Data.sql (MySQL 미사용)"
ws.cell(r, 18).value = ("결정(팀 지침 12/2 6절): MySQL 로 옮기지 않는다. 기존 JSON 파일 + events.db 유지, "
                        "새 데이터(사용자·미션·재고·예약·로드맵·실험·AI 기록)는 sqlite\n"
                        "남은 작업: Data.sql(설계서 v1.7 8.2 초안, 20개 테이블) 확정·파일 위치/연결 결정, 재시작 복원(NFR-06) 재검증")
# INF-02: React 대시보드 전환 → 보류
r = rows["INF-02"]
ws.cell(r, 2).value = "신규 화면 React 빌드 구성 (보류)"
for col in range(5, 17):          # 보류라 계획 O 를 뺀다
    if ws.cell(r, col).value == "O":
        ws.cell(r, col).value = None
ws.cell(r, 18).value = ("[보류 12/2 팀장 결정] 기존 static/ 순수 HTML/JS 화면은 그대로 둔다. 신규 화면(미션·재고·지표·AI)의 React 전환은 보류 — "
                        "계획 열에서 뺐다. 보류 중에는 기능 담당이 API 부터 구현\n현재: 순수 HTML/JS(static/)로 관제·작업·사이트 관리 동작")
# 트래픽: 전략 스위치
for rid in ("FR-S-05", "FR-S-06", "FR-S-07"):
    note_append(rid, "[지침 12/2] 새 전략(traffic_control=RESERVATION)으로 추가. 기존 점유 존(ZONE, traffic.py)은 기본 전략으로 유지, 기존 테스트 통과 필수")
note_append("FR-A-12", "[지침 12/2] traffic_control = ZONE(기본) | RESERVATION | NONE 선택 포함")
for rid in ("FR-U-08", "FR-U-09", "FR-U-19", "FR-U-20", "FR-U-16", "FR-U-17", "FR-U-18", "FR-U-21"):
    note_append(rid, "[지침 12/2] React 보류 — 화면 기술은 보류 해제 시 결정, API 먼저")

# 현황요약 역할
w = wb["현황요약"]
for row in w.iter_rows():
    for c in row:
        if isinstance(c.value, str):
            c.value = (c.value.replace("(React 대시보드·인증·알림)", "(웹 화면 static·인증·알림, React 보류)")
                              .replace("(allocator·DB)", "(allocator·sqlite)"))

# 완성계획: 결정 사항
w = wb["완성계획"]
DECIDED = {
    "교통 제어": "[결정 12/2] 로드맵 예약을 새 전략으로 만들고 점유 존 방식은 지우지 않는다. 설정(traffic_control)으로 고르며 기본값은 점유 존. 기존 동작·테스트 유지",
    "저장소": "[결정 12/2] MySQL 로 옮기지 않는다. JSON 파일 + events.db 유지, 신규 데이터(사용자·미션·재고·예약·AI)는 sqlite. 스키마 생성 SQL 은 Data.sql(산출물)",
    "웹 UI": "[결정 12/2] 기존 static/ 화면 유지. 신규 화면 React 전환은 보류(팀장 결정), 보류 중에는 API 부터",
}
for row in w.iter_rows():
    if row[0].value in DECIDED:
        row[2].value = DECIDED[row[0].value]
for row in w.iter_rows():
    for c in row:
        if isinstance(c.value, str) and "MySQL 이전" in c.value:
            c.value = c.value.replace("MySQL 이전", "sqlite 스키마(신규 데이터)")
        if isinstance(c.value, str) and "DB 스키마·Alembic 골격" in c.value:
            c.value = c.value.replace("DB 스키마·Alembic 골격", "sqlite 스키마(Data.sql) 골격")

# 남은작업: 상태·비고를 구현진도표(12/2) 값으로
w = wb["남은작업"]
w["A1"] = w["A1"].value.replace("11/14 기준", "12/2 기준")
for row in w.iter_rows(min_row=4):
    rid = row[2].value
    if rid in rows:
        r = rows[rid]
        row[3].value = (row[3].value.split("] ", 1)[0] + "] " + ws.cell(r, 2).value) if row[3].value and "] " in row[3].value else ws.cell(r, 2).value
        row[5].value = ws.cell(r, 17).value
        row[6].value = ws.cell(r, 18).value
        if rid == "INF-02":
            row[7].value = "보류"

wb.save(dst)
print("saved", dst)
