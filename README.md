# DELIS-Lite · 물자 재고관리

엑셀로 받은 재고를 한꺼번에 등록하고, 소모 이력과 재고 현황을 확인하는 Python 데스크톱 앱입니다. 군 복무 중 접한 물자관리 절차를 바탕으로 수업의 CRUD 과제를 확장했습니다. 학습용 데이터에 맞춰 만든 개인 프로젝트입니다.

**Python · PyQt5 · MySQL 8 · pandas · Matplotlib**　|　2026.07–08

## 재고 목록이 늦게 뜨는 원인 찾기

DB 조회와 표를 채우는 시간을 나눠 측정했습니다. 당시 개발 로그에서 조회는 약 0.01초였지만, 화면에 행을 채우는 데 약 10.32초가 걸렸습니다. 셀을 넣을 때마다 열 너비를 다시 계산하는 구간을 찾아, 일괄 삽입 중에는 헤더의 자동 크기 조절과 정렬, 시그널, 화면 갱신을 잠시 끄고 마지막에 복구했습니다.

수정 후 기록된 표 채우기 시간은 **0.01~0.04초**입니다. 당시 로컬 실행 로그의 관측값이며, 데이터 크기와 실행 환경에 따라 달라집니다. [표 갱신 코드](InventoryTab.py)

## 코드 읽는 순서

| 사용자 동작 | 처리 과정 | 관련 코드 |
| --- | --- | --- |
| 엑셀·CSV 등록 | 필수 열 확인 → 재고번호와 품명별 수량 합산 → 기존 재고에 반영 | [입력 처리](service.py) · [DB 저장](db.py) |
| 소모 처리 | 재고 차감 → 변동 이력 기록 → 이력 탭에서 조회 | [물자 관리](InventoryTab.py) · [입출고 이력](HistoryTab.py) |
| 통계 조회 | 재고 부족, 자산 가치, 소모 상위 품목 표시 | [대시보드](DashboardTab.py) |

가져오기 파일은 아래 열 이름을 그대로 사용합니다.

| 재고번호 (NSN) | 품명 | 조달단가 | 보유수량 |
| --- | --- | ---: | ---: |
| DEMO-001 | 연습용 케이블 | 1200 | 3 |
| DEMO-001 | 연습용 케이블 | 1200 | 2 |

빈 DB에 이 두 행을 한 번 등록하면 수량 5인 품목이 한 건 생깁니다. 같은 파일을 다시 등록하면 기존 수량에 더해집니다.

## 로컬 실행

Python과 MySQL 8을 준비하고, 저장소 루트에서 가상환경을 활성화합니다. 아래 명령은 Bash 기준입니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install PyQt5 'PyMySQL[rsa]' pandas matplotlib openpyxl
```

1. MySQL에서 연습용 DB `delis_db`와 테이블 생성·조회·등록·수정·삭제 권한이 있는 로컬 계정을 준비합니다. 아래 명령 중 [스키마](create_table.sql) 적용은 빈 DB에 한 번만 수행합니다.
2. `users`에 앱 로그인용 테스트 행(`user_id`, `password`, `name`)을 추가합니다. 이 학습용 앱은 입력값을 직접 비교하므로 임의의 연습용 값만 사용하세요. 앱 로그인 계정과 MySQL 접속 계정은 별개입니다.
3. 실행할 터미널에서 아래 환경변수를 설정합니다. 기본 접속 대상은 `127.0.0.1:3306`, 사용자 `delis`, DB `delis_db`입니다. 필요하면 `DELIS_DB_HOST`, `DELIS_DB_PORT`, `DELIS_DB_NAME`을 변경합니다.

```bash
export DELIS_DB_USER=delis
mysql -h 127.0.0.1 -u "$DELIS_DB_USER" -p delis_db < create_table.sql
# 이 시점에 users 테이블에 앱용 테스트 행을 추가합니다.
read -rs -p 'MySQL password: ' DELIS_DB_PASSWORD
export DELIS_DB_PASSWORD
python main.py
```

## 연결 설정 테스트

```bash
python -m unittest -v test_db_config
```

MySQL 연결을 대체해 환경변수 적용, 비밀번호 누락 처리, 모듈을 불러올 때 연결이 발생하지 않는지 검사합니다. GUI 동작과 실제 DB의 읽기·쓰기는 별도로 확인해야 합니다.
