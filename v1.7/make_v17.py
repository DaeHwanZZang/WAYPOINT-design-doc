"""설계서 v1.7 생성: v1.0 HTML(요구 ID 기준) + 팀 지침(2026-12-02)·진도표(12/2) 동기화.

v1.0 은 소스가 없는 단일 HTML 이라 문자열 치환으로 고친다. 치환마다 기대 횟수를 검사해
v1.0 이 바뀌어 대상이 사라지면 멈춘다.

실행 (이 폴더에서): ../../AMR-fms/.venv/bin/python make_v17.py [--html]
결과: 설계서_v1.7.html, (3팀)설계서_v1.7(이름들).pdf, Data.sql
"""
import html as H
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE.parent / "(3팀)설계서_v1.0.html"
OUT_HTML = HERE / "설계서_v1.7.html"
OUT_PDF = HERE / "(3팀)설계서_v1.7(김대환,김민준,최민석,박시현,안태현).pdf"
DATA_SQL = HERE / "Data.sql"
sys.path.insert(0, str(HERE / "tools"))
import ddl_sqlite  # noqa: E402

s = SRC.read_text(encoding="utf-8")


def R(old, new, count=1):
    global s
    n = s.count(old)
    if n == count:
        s = s.replace(old, new)
        return
    # 공백(줄바꿈 포함) 차이는 허용
    pat = re.compile(r"\s+".join(re.escape(w) for w in old.split()))
    n = len(pat.findall(s))
    if n != count:
        raise SystemExit(f"치환 대상 {n}회 (기대 {count}회): {old[:80]!r}")
    s = pat.sub(lambda _: new, s)


# ── 1. 판·날짜·개정 이력 ─────────────────────────────────────────────
R("<title>(3팀) 설계서 v1.0", "<title>(3팀) 설계서 v1.7")
R("<b>(3팀) 설계서 v1.0</b>", "<b>(3팀) 설계서 v1.7</b>")
R("version<br>&nbsp;&nbsp;v1.0</td>", "version<br>&nbsp;&nbsp;v1.7</td>")
R('<div class="cv-date">2026.10.28</div>', '<div class="cv-date">2026.12.02</div>')
R("<tr><th>버 전</th><td>1.0</td></tr> <tr><th>작성일</th><td>2026-10-28</td></tr>",
  "<tr><th>버 전</th><td>1.7</td></tr> <tr><th>작성일</th><td>2026-12-02 (최초 2026-10-28)</td></tr>")
i = s.find("<th>버전업 변경(또는 추가)내용</th>")
j = s.find("</tbody>", i)
REV17 = ("<tr><td class=\"c\">1.7</td><td class=\"c\">김대환</td><td class=\"c\">2026-12-02</td>"
         "<td>팀 개발 지침(2026-12-02)·구현 진도표(12/2)·GitHub Task 이슈와 동기화. 요구 ID·기능 범위는 v1.0 그대로 두고 "
         "기술 결정을 반영: 저장소 sqlite(MySQL 미사용, JSON·events.db 유지, 신규 데이터만 sqlite — 8.2 DDL을 sqlite로 변환, Data.sql), "
         "트래픽 전략 스위치(점유 존 기본 + 로드맵 예약 신규), 웹 화면 기존 static 유지·React 전환 보류, "
         "리포 이름(AMR-fms·AMR-simulator·design-doc)·브랜치 운영, 일정(12/9 기능 동결). 상세는 「v1.7 개정 사항」.</td></tr>"
         "<tr><td class=\"c\">참고</td><td class=\"c\">김대환</td><td class=\"c\">11-25~11-26</td>"
         "<td>v1.1~v1.6 은 제안서 v1.2·당시 코드 기준으로 요구 ID를 새로 매긴 별도 개정판이다. 팀 작업 기준(이슈·진도표)과 ID가 달라 "
         "참고용으로만 둔다(design-doc 리포 <code>v1.6/</code>).</td></tr>")
s = s[:j] + REV17 + s[j:]

# ── 2. v1.7 개정 사항 (목차 뒤, 1장 앞) ──────────────────────────────
V17 = """<h1 id="v17" class="chapter"><span class="hn">v1.7</span> <span class="hbar">개정 사항 — 팀 지침 · 진도표 동기화</span></h1>
<p>v1.7 은 v1.0 의 요구 ID(FR-U-01~21, FR-A-01~26, FR-S-01~26, 표 2.3 AI 모듈)와 기능 범위를 그대로 둔 채, 2026-12-02 확정한
<b>팀 개발 지침</b>(<code>AMR-fms/docs/team-agent-guide.md</code>, AMR-simulator 에 같은 사본)과 <b>구현 진도표</b>(12/2 기준),
GitHub 프로젝트 보드(<code>GC-WAYPOINT/projects/3</code>)의 Task 이슈에 맞춰 고친 판이다. 둘이 다르면 지침이 우선한다.
진도표의 SIM·INF·EXT ID 는 v1.0 의 표 1.1·부록 A.7 에서 뽑은 것과 설계서에 없는 추가 구현이다.</p>
<p class="tcap">&lt;표 v.1&gt; v1.7 에서 바뀐 결정</p>
<table class="t"><colgroup><col style="width:16%"><col style="width:30%"><col style="width:54%"></colgroup>
<thead><tr><th>구분</th><th>v1.0</th><th>v1.7 (팀 지침 2026-12-02)</th></tr></thead><tbody>
<tr><td>저장소</td><td>MySQL 8.0 + SQLAlchemy + Alembic</td><td><b>MySQL 로 옮기지 않는다.</b> 기존 JSON 파일(현장·맵·location·로봇 배정·작업)과 sqlite <code>events.db</code>(이벤트·알림·webhook 대기열)를 유지하고,
새 데이터(사용자·미션·재고·예약·로드맵·실험·AI 기록)는 <b>sqlite</b> 로 만든다. 스키마 생성 SQL 은 파일(<code>Data.sql</code>, 산출물)로 남긴다 — 8.2 의 DDL 을 sqlite 문법으로 바꿨다. 단일 프로세스·worker 1개 전제. 진도표 INF-01</td></tr>
<tr><td>트래픽 제어</td><td>로드맵 그래프 + 시공간 예약 + 통행권이 유일한 방식</td><td>현재 구현된 <b>점유 존 교통</b>(<code>fms_server/traffic.py</code>: 맵 정원·점유 존 예약·증거 기반 해제, EXT-01)은 지우지 않는다.
로드맵 그래프(FR-A-07)·경로(FR-S-05)·시공간 예약(FR-S-06)·통행권(FR-S-07)은 <b>새 전략</b>으로 추가하고 정책 설정(<code>traffic_control</code> = <code>ZONE</code> | <code>RESERVATION</code> | <code>NONE</code>)으로 고른다.
<b>기본값은 ZONE(점유 존)</b>이고, 기존 동작과 테스트가 그대로 통과해야 한다.</td></tr>
<tr><td>웹 화면</td><td>React + Vite(TypeScript) 대시보드 전 화면</td><td>기존 화면(<code>fms_server/static/</code> 순수 HTML/JS, 빌드·CDN 없음)은 그대로 둔다. 신규 화면(미션·재고·지표·AI)의 React 전환은 <b>보류</b>한다(2026-12-02 팀장 결정).
보류 중에는 각 기능 담당이 API 부터 구현하고, 화면 기술은 보류를 풀 때 정한다. 5장 화면 설계(배치·요소·동작)는 구현 기술과 관계없이 유지한다. 진도표 INF-02</td></tr>
<tr><td>프로토콜</td><td>schemas.py ↔ schemas.hpp 동기화</td><td>원본은 <code>AMR-fms/common/{schemas,map_model,map_annotations}.py</code>. 바꾸려면 이슈 댓글로 팀장 승인 → 원본 수정 → <code>AMR-simulator/viewer/common/</code> 사본 <code>cp</code>(test_common_sync.py 검사) → C++ 포팅(팀장)</td></tr>
<tr><td>리포 · 기준 버전</td><td>AMR&#95;master, AMR&#95;client</td><td><code>GC-WAYPOINT/AMR-fms</code>(FMS 서버·웹·common 원본, 기준 <code>v0.3.0</code>), <code>GC-WAYPOINT/AMR-simulator</code>(로봇 클라이언트·뷰어·맵 도구·실험, 기준 <code>v1.7</code>),
<code>GC-WAYPOINT/design-doc</code>(본 설계서). 두 코드 리포는 형제 폴더로 둔다</td></tr>
<tr><td>협업</td><td>기능 브랜치 → PR → 팀장 리뷰</td><td>작업 단위 = 보드의 Task 이슈 <code>[요구ID] 기능</code>. 구성원 브랜치 <code>dev/&lt;이름&gt;</code> → <code>main</code> PR, <code>git merge origin/main</code> 으로 최신화(rebase·force push 금지).
매일 22시까지 push·PR, <b>23시 팀장 리뷰·병합</b>. 점검일 전날 병합 뒤 시험이 통과하면 팀장이 <code>main</code> 에 태그(minor +1). 커밋 첫 줄 <code>[요구ID] 내용</code>, 본문 <code>Refs #이슈</code></td></tr>
<tr><td>일정</td><td>11/24~12/21, 12/13 기능 동결</td><td>진도 점검 12/2(v0.3)·12/3(v0.4)·12/4(v0.5)·12/7(v0.7)·12/8(v0.9)·<b>12/9(v1.0, 기능 동결)</b>. 1.2 참고</td></tr>
<tr><td>범위</td><td>다층(승강기) 등은 범위 밖</td><td>이미 구현된 점유 존 교통·감속/일방통행·다층 승강기·현장 대피·예약 실행·webhook·픽업스테이션(진도표 EXT-01~07)은 유지한다. 새 기능과 충돌하면 기능 플래그로 끈다</td></tr>
</tbody></table>
<p class="tcap">&lt;표 v.2&gt; 진도표 · 이슈와의 대응</p>
<table class="t"><colgroup><col style="width:22%"><col style="width:78%"></colgroup><tbody>
<tr><td>요구 ID</td><td>2.5·2.6·표 2.3 의 ID 와 GitHub 이슈 제목 <code>[요구ID]</code>, 진도표 「요구 ID」 열이 같다. 담당도 v1.0 개발담당 그대로다</td></tr>
<tr><td>구현 상태</td><td>각 표의 「현재」 열은 v1.0 작성 시점(10/28) 값이다. 지금 상태는 진도표 「현재 상태」 열과 보드의 Status(Backlog·In progress·In review·Done)를 본다</td></tr>
<tr><td>시험</td><td>PR 전 AMR-fms <code>pytest -q fms_server/tests</code> 전체 통과, AMR-simulator <code>make -C robot && make -C robot test</code>. 실패 테스트를 지우거나 skip 하지 않는다</td></tr>
</tbody></table>"""
k = s.find('</section><h1 id="ch1" class="chapter">')
assert k > 0
s = s[:k] + "</section>" + V17 + s[k + len("</section>"):]
R('<div class="toc1"><a href="#ch1">1. 프로젝트 개요</a></div>',
  '<div class="toc1"><a href="#v17">v1.7 개정 사항 — 팀 지침 · 진도표 동기화</a></div><div class="toc1"><a href="#ch1">1. 프로젝트 개요</a></div>')
R('<b>(3팀) 설계서 v1.7</b><b><a href="#ch1">',
  '<b>(3팀) 설계서 v1.7</b><b><a href="#v17">v1.7 개정 사항</a></b><b><a href="#ch1">')

# ── 3. 저장소: MySQL → sqlite ────────────────────────────────────────
R('fill="#1d2433">MySQL</text>', 'fill="#1d2433">sqlite</text>', 32)          # 시퀀스 다이어그램 생명선
R("로컬 Mosquitto · FMS · MySQL, 로봇 N개 프로세스", "로컬 Mosquitto · FMS(JSON 파일 + sqlite), 로봇 N개 프로세스", 15)
R("·연동만 하는 외부 인프라(MQTT 브로커, MySQL, Cloud Storage)이다.",
  "·연동만 하는 외부 인프라(MQTT 브로커, Cloud Storage)이다. 저장소는 FMS 안의 JSON 파일과 sqlite 다(v1.7).")
R('font-weight="700" fill="#111">MySQL 8.0</text>', 'font-weight="700" fill="#111">sqlite · JSON</text>')
R('font-weight="700">MySQL 8</text>', 'font-weight="700">sqlite</text>', 2)
R('fill="#5a6372">SQLAlchemy · MySQL</text>', 'fill="#5a6372">sqlite3 · JSON 파일</text>')
R("외부: MQTT 브로커 · 로봇 × N · MySQL · Cloud Storage", "외부: MQTT 브로커 · 로봇 × N · Cloud Storage")
R('<td class="c st">완료</td><td>MySQL 이전 + 이벤트 로그</td>',
  '<td class="c st">완료</td><td>신규 데이터 sqlite 스키마(Data.sql) + 이벤트 로그 — JSON 파일·events.db 유지</td>')
R("FMS·MQTT·MySQL과 함께 동작", "FMS·MQTT와 함께 동작")
R("(개발 시) FMS 서버·MySQL</td>", "(개발 시) FMS 서버</td>")
R(" · Mosquitto · MySQL 8.0, 시연 로봇", " · Mosquitto, 시연 로봇")
R("<td>db · event_log</td><td>MySQL 저장소, 이벤트·알림 기록</td>",
  "<td>db · event_log</td><td>sqlite 저장소(신규 데이터) · events.db 이벤트·알림 기록</td>")
R("DB는 MySQL 8.0(InnoDB, utf8mb4)이고 ORM은 SQLAlchemy 2.x, 스키마 변경은 Alembic 마이그레이션으로만 한다.",
  "저장소는 v1.7(팀 지침 6절)에서 바뀌었다. <b>MySQL 은 쓰지 않는다.</b> 기존 JSON 파일(현장·맵·맵 버전·location·로봇 배정·작업, "
  "<code>FMS_DATA_ROOT</code> 아래)과 sqlite <code>events.db</code>(이벤트·알림·webhook 대기열)는 유지하고, 새 데이터(사용자·로드맵·미션·재고·예약·실험·AI 기록)만 "
  "sqlite 테이블로 만든다(Python 표준 <code>sqlite3</code>). 아래 ERD·테이블 명세는 v1.0 의 논리 설계 그대로이며, JSON·events.db 로 유지하는 표는 그 저장 위치에 같은 필드를 둔다"
  "(8.2 DDL 머리 주석에 대응표). 스키마는 생성 SQL 파일(<code>Data.sql</code>)로 관리하고 바꿀 때 같이 고친다.")
R("<tr><td>DB</td><td>MySQL, SQLAlchemy, Alembic</td><td>MySQL 8.0 (개발 · 배포 모두 Docker <code>mysql:8.0</code>), SQLAlchemy 2.x</td></tr>",
  "<tr><td>DB</td><td>sqlite 3 (Python <code>sqlite3</code>) + JSON 파일</td><td>MySQL 미사용(v1.7). 기존 JSON·<code>events.db</code> 유지, 신규 테이블은 <code>Data.sql</code>. DB 서버·컨테이너 없음</td></tr>")
R("Mosquitto(:1883), MySQL(:3306 내부), 시연 로봇", "Mosquitto(:1883), 시연 로봇")
R("├── migrations/                     # Alembic", "├── sql/Data.sql                    # sqlite 스키마 생성 SQL (v1.7)")
R("DB 스키마 · Alembic 마이그레이션", "sqlite 스키마(Data.sql)")

# DDL 블록 → sqlite
m = re.search(r'(<pre class="code small">)(-- WAYPOINT FMS schema v1\.0 \(MySQL 8\.0\).*?)(</pre>)', s, re.S)
mysql_ddl = H.unescape(re.sub(r"<[^>]+>", "", m.group(2)))
sqlite_ddl = ddl_sqlite.convert(mysql_ddl)
sqlite_ddl = sqlite_ddl.replace(
    "traffic_control        TEXT NOT NULL DEFAULT 'RESERVATION' CHECK (traffic_control IN ('NONE','RESERVATION'))",
    "traffic_control        TEXT NOT NULL DEFAULT 'ZONE' CHECK (traffic_control IN ('NONE','ZONE','RESERVATION'))")
assert "DEFAULT 'ZONE'" in sqlite_ddl
tables = ddl_sqlite.validate(sqlite_ddl)
DATA_SQL.write_text(sqlite_ddl, encoding="utf-8")
s = s[:m.start(2)] + H.escape(sqlite_ddl, quote=False) + s[m.end(2):]

# ── 4. 트래픽 전략 스위치 ────────────────────────────────────────────
R('<td class="c">enum</td><td>NONE | RESERVATION</td>',
  '<td class="c">enum</td><td>ZONE(기본, 점유 존) | RESERVATION(로드맵 예약) | NONE</td>')
R("ENUM('NONE','RESERVATION')</span></td><td class=\"c\">N</td><td class=\"c\"></td><td class=\"c\">RESERVATION</",
  "ENUM('NONE','ZONE','RESERVATION')</span></td><td class=\"c\">N</td><td class=\"c\"></td><td class=\"c\">ZONE</")
R("<tr><td>TrafficManager · DeadlockDetector</td><td>시공간 예약, 통행권 확장, location 대기 지점·동시 접근 제한, 시험 예약(dry-run) API, 교착 감지·해소</td><td><code>traffic.py</code></td><td>최민석</td><td>개발</td></tr>",
  "<tr><td>TrafficManager · DeadlockDetector</td><td>전략 스위치(<code>traffic_control</code>): ZONE = 기존 점유 존 교통(기본, 유지) / RESERVATION = 시공간 예약·통행권 확장(신규). location 대기 지점·동시 접근 제한, 시험 예약(dry-run) API, 교착 감지·해소</td>"
  "<td><code>traffic.py</code>(점유 존, 기존) + 신규 예약 전략 모듈</td><td>최민석</td><td>일부</td></tr>")
R("정책은 이력 행으로 쌓아 두어,", "트래픽 전략(<code>traffic_control</code>)은 ZONE(기존 점유 존, 기본값)·RESERVATION(로드맵 그래프 + 시공간 예약)·NONE 중에서 고른다(v1.7). 정책은 이력 행으로 쌓아 두어,")

# ── 5. 웹: React 보류 ────────────────────────────────────────────────
R('opacity=".92">React + Vite</text>', 'opacity=".92">static HTML/JS</text>')
R("<td>웹 대시보드 (React)</td>", "<td>웹 대시보드 (static HTML/JS, React 보류)</td>")
R("<td>React 대시보드 전 화면(5장),", "<td>웹 화면 전체(5장) — 기존 <code>static/</code> 순수 HTML/JS 확장, 신규 화면 React 전환은 보류,")
R("<td>React / TypeScript, WebSocket, FastAPI 기초, LLM API 연동</td>", "<td>HTML / JavaScript, WebSocket, FastAPI 기초, LLM API 연동</td>")
R('fill="#5a6372">React + Vite · 관제 · 미션 · 재고 · 관리 · AI</text>', 'fill="#5a6372">static HTML/JS · 관제 · 미션 · 재고 · 관리 · AI</text>')
R('fill="#5a6372">React · 브라우저</text>', 'fill="#5a6372">HTML/JS · 브라우저</text>')
R("<td>프레임워크</td><td>React + Vite</td><td>SVG 맵 렌더링 (20대 이하 충분)</td>",
  "<td>프레임워크</td><td>없음 — 기존 <code>fms_server/static/</code> 순수 HTML/JS (빌드·CDN 없음)</td><td>SVG/Canvas 맵 렌더링 (20대 이하 충분). React + Vite 전환은 보류(v1.7)</td>")
R('<td>언어</td><td>TypeScript <span class="chk">확인 필요</span></td>', '<td>언어</td><td>JavaScript (React 보류 중 TypeScript 미도입)</td>')
R("├── frontend/                       # React + Vite", "├── fms_server/static/              # 웹 화면 (순수 HTML/JS). React 신규 화면은 보류")
R("<tr><td>React 컴포넌트</td><td>PascalCase.tsx</td>", "<tr><td>React 컴포넌트 (보류, 도입 시)</td><td>PascalCase.tsx</td>")

# ── 6. 리포 이름 ─────────────────────────────────────────────────────
s = s.replace("AMR_master/maps/", "@@KEEP_MAPS@@")
R("org GC-WAYPOINT (AMR_master, AMR_client …) + AMR-simulator(public)",
  "org GC-WAYPOINT (AMR-fms, AMR-simulator, design-doc), 프로젝트 보드 projects/3")
R("GitHub <code>AMR-simulator</code> (org 반영: <code>GC-WAYPOINT/AMR_client</code>)", "GitHub <code>GC-WAYPOINT/AMR-simulator</code>")
R("리포(public, 메인)에 있고, org 리포 <code>GC-WAYPOINT/AMR_client</code>에는 필요한 버전을 수동으로 반영한다.",
  "리포(<code>GC-WAYPOINT/AMR-simulator</code>, public)에 있다.")
assert "AMR_client" not in s, s[s.find("AMR_client")-200:s.find("AMR_client")+50]
s = s.replace("AMR_master/frontend", "AMR-fms/fms_server/static")
s = s.replace("GC-WAYPOINT/AMR_master", "GC-WAYPOINT/AMR-fms").replace("AMR_master", "AMR-fms")
s = s.replace("@@KEEP_MAPS@@", "AMR-simulator/maps/")  # 고정 맵 원본

# ── 7. 1.1 범위 표 · 1.2 일정 · 1.3 협업 ─────────────────────────────
R("<th>현재</th><th>12/21 목표</th>", "<th>v1.0 작성 시점</th><th>12/9 목표</th>")
R("OS 2 브리지, 다층 맵(엘리베이터), WMS/MES 연동,", "OS 2 브리지, WMS/MES 연동,")
R("이 항목들은 본 설계서의 기능·API·DB 설",
  "다층 맵(승강기)은 v1.0 에서 범위 밖이었으나 이미 구현돼 유지한다(진도표 EXT-03). 이 항목들은 본 설계서의 기능·API·DB 설")
R("— 12/14~16 QA에서 치명 결함 0건", "— 12/10~11 검증·QA에서 치명 결함 0건")

a = s.find('<h2 id="s1-2">')
b = s.find('<h2 id="s1-3">')
SCHED = [
    ("12/2 (수)", "v0.3", "—", "41", "기구현 기능 확인 (FR-U-03·04·06·07·12·14·15, FR-A-02~06·09~11·13, FR-S-01~03·11·14·16, SIM-01~08·11·15·17·18, EXT-01~07)"),
    ("12/3 (목)", "v0.4", "v0.4.0 / v1.8", "13", "로그인·계정(FR-U-01·02, FR-A-01), 로드맵 자동 생성(FR-A-07)·그래프 A*(FR-S-05), 자재·컨테이너(FR-A-24), mqtt_logger·실행 메타(AIS-01·02), 원격 비상정지·점진 이상 주입·errors[](SIM-09·10·19), sqlite 스키마(INF-01), React(INF-02, 보류)"),
    ("12/4 (금)", "v0.5", "v0.5.0 / v1.9", "13", "미션 요청·목록(FR-U-08·09), 재고 조회(FR-U-20), 비상정지 해제(FR-U-13), 시공간 예약·통행권(FR-S-06·07), 장애 재배정(FR-S-10), 미션 분해·재고 추적·선후관계(FR-S-18~20), 시나리오·이벤트 로그(FR-A-18·21), 실험 맵(SIM-13)"),
    ("12/7 (월)", "v0.7", "minor +1", "27", "중간 점검: FMS + 로봇 10대 e2e(EXT-08). 작업 상세·미션 상세·취소(FR-U-10·11·19), 할당 COST(FR-S-04)·배정 근거(FR-S-25), 지연 재계산·교착·대기 지점·겹침(FR-S-08·09·24·12), 정책 설정(FR-A-12·23), 장애 주입(FR-A-22), 재고 보정(FR-A-25), 데이터셋·전처리(AIS-03~08·17·18·26), 러너 확장(SIM-12)"),
    ("12/8 (화)", "v0.9", "minor +1", "26", "운영 지표·히트맵·배터리 예측(FR-U-16~18), 사전 배정·통합 비용·OPT(FR-S-21~23), AI 추론(FR-S-15)·학습·평가·등록(AIS-09·12~16·19~21·23~25), 모델·학습·데이터셋 화면(FR-A-14·16·17), 실험 모니터(FR-A-19), 뷰어 예약 표시(SIM-16), 교차 회피(EXT-09)"),
    ("12/9 (수)", "v1.0", "minor +1", "14", "<b>기능 동결</b>. Copilot(FR-U-21, FR-S-26), 가중치 튜닝(FR-A-26), 모델 이력·실험 비교(FR-A-15·20), T-GCN·재학습(AIS-10·11·22), 부하 테스트(SIM-14), 시연 자동화·실험 보고서(EXT-10·11), MQTT 인증(INF-03), GCP 배포(INF-04), 테스트(INF-05)"),
]
rows = "".join(f"<tr><td class=\"c\">{d}</td><td class=\"c\">{v}</td><td class=\"c\">{t}</td><td class=\"c\">{n}</td><td>{x}</td></tr>" for d, v, t, n, x in SCHED)
SEC12 = f"""<h2 id="s1-2">1.2. 개발일정/산출물</h2><p>v1.7 에서 일정을 과목 일정에 맞춰 다시 잡았다. 개발은 <b>12/2(수)~12/9(수) 6일</b>에 진도표의 6단계(v0.3~v1.0, 실제 6주 분량을 압축)를 진행하고,
12/9 에 기능을 동결한다(v1.0 의 12/13 에서 앞당김). 점검일마다 팀장이 진도표의 「확인」 열을 채운다. 진도 점검 전날 23시 병합 뒤 시험이 통과하면 팀장이 <code>main</code> 에 태그를 붙인다
(AMR-fms <code>v0.4.0</code>, AMR-simulator <code>v1.8</code> 부터 점검마다 minor +1). 작업 단위는 GitHub 보드의 Task 이슈이며, 순서는 이슈의 목표 점검일이 빠른 것, 같은 날이면 다른 task 의 선행 조건인 것부터다
(예: FR-A-07 로드맵 그래프 → FR-S-05 경로 → FR-S-06 예약).</p>
<p class="tcap">&lt;표 1.2&gt; 진도 점검 일정 (구현 진도표 12/2 기준, 계획 기능 수는 그 점검이 목표인 항목)</p>
<table class="t"><colgroup><col style="width:12%"><col style="width:9%"><col style="width:15%"><col style="width:8%"><col style="width:56%"></colgroup>
<thead><tr><th>점검일</th><th>진도표</th><th>태그 (fms / sim)</th><th>계획 수</th><th>주요 기능 (요구 ID)</th></tr></thead><tbody>{rows}</tbody></table>
<p>12/9 이후 일정(검증·QA 12/10~11, 최종 리허설 12/14, 평가발표회 12/16, 산출물 제출 12/18)은 진도표 「완성계획」 시트의 계획이다 <span class="chk">확인 필요</span>.</p>
<p class="tcap">&lt;표 1.3&gt; 단계별 산출물</p><table class="t"><colgroup><col style="width:30%"><col style="width:33%"><col style="width:20%"><col style="width:17%"></colgroup><thead><tr><th>산출물</th><th>형태</th><th>담당</th><th>시점</th></tr></thead><tbody>
<tr><td>설계서</td><td>PDF · HTML (본 문서, <code>GC-WAYPOINT/design-doc</code>)</td><td>전원 / 병합 김대환</td><td>v1.7 12/2</td></tr>
<tr><td>FMS 서버 · 웹 화면</td><td>GitHub <code>GC-WAYPOINT/AMR-fms</code> (웹: <code>fms_server/static/</code>)</td><td>최민석 · 박시현 · 김민준 · 안태현 · 김대환</td><td>12/9 동결</td></tr>
<tr><td>로봇 클라이언트 · 맵 도구 · 뷰어 · 브로커 설정 · 실험</td><td>GitHub <code>GC-WAYPOINT/AMR-simulator</code></td><td>김대환</td><td>12/9 동결</td></tr>
<tr><td>DB 스키마</td><td><code>Data.sql</code> (sqlite 생성 SQL)</td><td>박시현</td><td>12/3 (INF-01)</td></tr>
<tr><td>학습 스크립트 · 데이터셋 · 모델 파일</td><td>학습 스크립트(<code>ai/train/</code>) + Cloud Storage + model_card.json</td><td>안태현</td><td>12/9</td></tr>
<tr><td>구현 진도표</td><td>xlsx (점검일마다 확인 열 갱신)</td><td>김대환</td><td>12/2~12/9</td></tr>
<tr><td>QA 결과서</td><td>체크리스트 + pytest 리포트</td><td>전원</td><td>12/11 <span class="chk">확인 필요</span></td></tr>
<tr><td>실험 결과 보고서</td><td>결과표·그래프·통계 검정</td><td>안태현 · 김대환</td><td>12/11 <span class="chk">확인 필요</span></td></tr>
<tr><td>최종 보고서 · 발표 자료 · 시연 영상</td><td>문서 / 발표 자료 / mp4</td><td>전원</td><td>12/15~12/18 <span class="chk">확인 필요</span></td></tr>
</tbody></table>"""
s = s[:a] + SEC12 + s[b:]
R("협업은 GitHub org <code>GC-WAYPOINT</code>에서 기능 브랜치 → PR → 팀장 리뷰 후 병합으로 하며, 프로토콜 스키마(<code>schemas.py</code> ↔ <code>schemas.hpp</code>) 변경 PR에는 동기화 대상 레포를 명시한다. 12/07 중간 점검(로봇 10대 e2e)의 핵심 경로는 ②와 ③이므로 두 담당은 W1부터 매일 인터페이스를 맞춘다.",
  "협업은 GitHub org <code>GC-WAYPOINT</code>의 프로젝트 보드(projects/3) Task 이슈 단위로 한다. 구성원마다 <code>dev/&lt;이름&gt;</code> 브랜치(minjun·minseok·sihyun·taehyun·daehwan)에서 구현해 <code>main</code> 으로 PR 을 올리고, "
  "매일 22시까지 push·PR, 23시에 팀장이 리뷰·병합한다(충돌 난 PR 은 보류, 작성자가 다음 날 <code>git merge origin/main</code> 으로 푼다). 한 번에 하나의 task 만 In progress 로 두고, 범위는 이슈의 「남은 작업」과 이 설계서의 해당 요구 ID 다. "
  "프로토콜 스키마는 <code>AMR-fms/common</code> 이 원본이며 바꾸려면 먼저 팀장 승인을 받는다(v1.7 개정 사항). 절차 전문은 <code>docs/team-agent-guide.md</code>. "
  "12/7 중간 점검(로봇 10대 e2e)의 핵심 경로는 ②와 ③이므로 두 담당은 매일 인터페이스를 맞춘다.")
R("화면은 모두 김민준이 구현하고,", "화면은 모두 김민준이 구현하고(React 전환 보류 중에는 기능 담당이 API 를 먼저 만든다),")

# ── 8. 남은 옛 값 ────────────────────────────────────────────────────
R("<tr><td>DB_URL</td><td>mysql+pymysql://fms:***@host:3306/waypoint</td><td></td></tr>",
  "<tr><td>FMS_DATA_ROOT</td><td>fms_server/maps/</td><td>JSON 파일·events.db·신규 sqlite 파일의 위치 (MySQL 접속 정보 없음, v1.7)</td></tr>")
R("<td>12/13 저녁 시작, 10분마다", "<td>12/9 저녁 시작, 10분마다")
R("기능 동결(12/13)", "기능 동결(12/9)", 2)
R("시연 서버 mosquitto 설정</td><td>김대환</td><td>12/13</td>", "시연 서버 mosquitto 설정</td><td>김대환</td><td>12/9</td>")

OUT_HTML.write_text(s, encoding="utf-8")
print("html:", OUT_HTML.name, len(s), "bytes · sqlite 테이블", len(tables))
if "--html" not in sys.argv:
    import print_pdf
    print_pdf.print_pdf(OUT_HTML, OUT_PDF)
    import subprocess
    print(subprocess.run(["pdfinfo", str(OUT_PDF)], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0], "쪽")
