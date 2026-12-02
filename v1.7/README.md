# 설계서 v1.7

v1.0(2026-10-28, 요구 ID 기준)에 팀 지침(2026-12-02)과 진도표(12/2)를 반영한 판이다. 바뀐 내용은 문서 앞부분의 「v1.7 개정 사항」 장과 `../동기화_점검_2026-12-02.md` 에 있다.

결과물:
- `(3팀)설계서_v1.7(김대환,김민준,최민석,박시현,안태현).pdf`: 제출본, 241쪽
- `설계서_v1.7.html`: 웹 보기 (왼쪽 목차)
- `Data.sql`: sqlite 스키마 생성 SQL (신규 데이터 20개 테이블)

## 빌드 (이 폴더에서)

```bash
../../AMR-fms/.venv/bin/python make_v17.py          # HTML + Data.sql + PDF
../../AMR-fms/.venv/bin/python make_v17.py --html   # HTML·Data.sql 만
```

- 입력은 `../(3팀)설계서_v1.0.html` 이다. v1.0 은 소스가 없는 단일 HTML 이라 `make_v17.py` 가 문자열을 치환해 고친다. 치환할 때마다 대상이 몇 번 나오는지 검사한다.
- `tools/ddl_sqlite.py`: v1.0 의 MySQL DDL 을 sqlite 로 바꾸고 sqlite3 로 실행해 검증한다.
- `tools/print_pdf.py`: Chrome DevTools 로 60쪽씩 인쇄한 뒤 `pdfunite` 로 합친다. 문서가 커서 `chrome --print-to-pdf` 로 한 번에 찍으면 "Printing failed" 가 난다. 그래서 PDF 에 글꼴이 중복으로 들어가 크기가 약 36 MB 다.
