# 스타벅스 매장 정보 수집 프롬프트 기록

## 일시: 2026-01-07

### 1. 요청 배경
`starbucks_stores/agent_prd_scraping.md`에 정의된 요구사항에 따라 전국 스타벅스 매장 정보를 수집하고 CSV로 저장하기 위함.

### 2. 주요 프롬프트 내용
- `p_sido_cd=01`부터 `17`까지 전국 매장 정보를 수집하는 파이썬 코드 작성 요청.
- 수집 과정을 확인할 수 있는 로그 기록 (`loguru` 사용).
- 수집된 결과를 하나의 CSV 파일로 저장.
- 파일명 형식: `{YYYYMMDD}_{HHMMSS}_starbucks_stores.csv`

### 3. 수행 결과
- **스크립트:** `starbucks_stores/scraper.py` 생성
- **로그 파일:** `starbucks_stores/scraper.log`
- **데이터 파일:** `starbucks_stores/20260107_223120_starbucks_stores.csv`
- **수집된 매장 수:** 총 2,106개

### 4. 수집 상세 정보
- **URL:** `https://www.starbucks.co.kr/store/getStore.do?r=W046V4EB3G`
- **Method:** POST
- **주요 파라미터:** `p_sido_cd` (01~17), `in_biz_cds`, `ins_lat`, `ins_lng` 등
