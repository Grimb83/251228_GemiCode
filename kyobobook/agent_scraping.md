# 교보문고(Kyobobook) 도서 데이터 수집 명세서

## 0. 프롬프트 작성시, 항상 기록할 것!

문서명 : `prompt_history.md`

## 1. 개요

이 문서는 교보문고(https://www.kyobobook.co.kr)에서 도서 데이터를 수집하기 위한 기술적 명세를 정의합니다.

## 2. 타겟 URL 및 네트워크 정보

스크래핑을 수행하기 위해 브라우저 개발자 도구(F12)의 Network 탭을 분석하여 다음 정보를 기입해주세요.

### 2.1 실제 데이터를 가져오는 URL

- URL: `https://product.kyobobook.co.kr/api/gw/pdt/category/all?page=1&per=20&saleCmdtDvsnCode=KOR&saleCmdtClstCode=330143&isEvent=false&isPackage=false&isMDPicked=false&sort=new`
- Method: `GET`

### 2.2 Request Headers

요청 시 필요한 헤더 정보를 입력하세요. (User-Agent, Referer, Cookie 등)

```text
referer
https://product.kyobobook.co.kr/category/KOR/330143
sec-ch-ua
"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"
sec-ch-ua-mobile
?0
sec-ch-ua-platform
"Windows"
sec-fetch-dest
empty
sec-fetch-mode
cors
sec-fetch-site
same-origin
user-agent
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36
```

### 2.3 Payload (Parameters)

GET 요청의 쿼리 파라미터 또는 POST 요청의 바디 데이터를 입력하세요.

- 페이지 번호 파라미터 식별 필요
- 페이지당 출력 개수 파라미터 식별 필요

```text
page=1&per=20&saleCmdtDvsnCode=KOR&saleCmdtClstCode=330143&isEvent=false&isPackage=false&isMDPicked=false&sort=new
```

### 2.4 응답 예시 (Response Example)

서버로부터 받은 응답의 일부(HTML 구조 또는 JSON 포맷)를 입력하세요. 파싱할 때 참고가 됩니다.

```JSON
<!-- 또는 JSON -->
<!-- tabContents 의 하위 정보를 모두 수집해주세요! 응다은 JSON으로 받습니다.-->
{
    "data": {
        "totalCount": 700,
        "tabContents": [
```

해당 도서가 HTML로 보여질 때의 예시입니다.

```HTML
<div class="prod_area horizontal"><div class="prod_thumb_box size_lg"><a class="prod_link" href="https://product.kyobobook.co.kr/detail/S000218939066"><span class="img_box"><img data-kbbfn="s3-image" loading="lazy" alt="AI 로봇 구조 교과서" src="https://contents.kyobobook.co.kr/sih/fit-in/300x0/pdt/9788964947760.jpg" data-src="https://contents.kyobobook.co.kr/sih/fit-in/300x0/pdt/9788964947760.jpg"></span></a><div class="prod_viewer_control"><a href="https://product.kyobobook.co.kr/detail/S000218939066" target="_blank" class="btn_prod_viewer"><span class="ico_blank"></span><span class="text">새창보기</span></a><button type="button" class="btn_prod_viewer" data-kbbfn="preview-item" data-kbbfn-pid="S000218939066"><span class="ico_preview"></span><span class="text">미리보기</span></button></div></div><div class="prod_info_box"><div class="auto_overflow_wrap prod_name_group">
          <div class="auto_overflow_contents">
              <div class="auto_overflow_inner">
                  <a href="https://product.kyobobook.co.kr/detail/S000218939066" class="prod_info">
                      <span class="prod_name">
                          AI 로봇 구조 교과서
                      </span>
                  </a>
              </div>
          </div>
      </div><span class="prod_author"><a href="https://search.kyobobook.co.kr/search?keyword=유승남">유승남</a>
     ·
    보누스
    <span class="date"> · 2026.01.15</span></span><div class="prod_price"><span class="percent">10%</span><span class="price"><span class="val">20,700</span><span class="unit">원</span></span><span class="price_normal"><span class="text">정가</span><s class="val">23,000원</s></span><span class="gap">|</span><span class="point">1,150p</span></div><p class="prod_introduction">현직 로봇 연구자가 인공지능 로봇의 구조와 원리를 상세히 설명한 책이다. 엔비디아, 테슬라, 구글 등 글로벌 빅테크 기업들이 주도하는 AI 로봇 산업의 최신 기술 트렌드는 물론이고 로봇이 세상을 감각하고 이해하며 행동하는 원리를 간명하게 소개한다.
시각과 청각을 통합하는 멀티모달 AI, 스스로 시행착오를 겪으며 성장하는 강화학습, 가상 공간을 활용한 시뮬레이션 등 로봇을 똑똑하게 만드는 구체적인 기술들을 풍부한 사례와 함께 책에 담았다. 나아가 기술적 지식을 넘어 로봇의 자아 인식, 윤리적 책임, 인간과의 공존 가능성이라는 철학적 질문까지 던진다. AI 로봇의 현재와 미래를 꿰뚫어 보고 싶은 독자에게 이 책은 친절하고 깊이 있는 안내서가 돼준다.</p><div class="prod_bottom"><div class="review_summary_wrap type_sm"><span class="review_klover_box"><span class="review_klover_text font_size_xxs">0.0</span></span></div><button class="btn_wish_icon" type="button" data-kbbfn="wish-item" data-kbbfn-myrcode="001" data-kbbfn-nbopcode="001" data-kbbfn-id="S000218939066" data-kbbfn-bid="9788964947760"><span class="ico_wish"></span><span class="hidden">관심 등록</span></button></div></div></div>
```

## 3. 수집할 데이터 항목

각 도서 아이템에서 추출해야 할 정보입니다.

- **제목:** 도서 제목
- **저자:** 저자 정보
- **출판사:** 출판사 정보
- **발행일:** 도서 발행일
- **정가:** 정가 (정수형 변환)
- **판매가:** 할인이 적용된 판매 가격 (정수형 변환)
- **리뷰 수:** 리뷰 개수 (정수형 변환)
- **페이지수 수:**
- **평점:** 별점 또는 평점
- **판매지수/순위:** 판매 지수 또는 카테고리 내 순위
- **상세 페이지 URL:** 각 도서의 상세 정보 페이지 링크

## 4. 데이터 수집 프로세스 및 요구사항

다음의 요구사항을 반영하여 코드를 작성합니다.

1.  **도구 및 라이브러리**
    - 언어: Python 3
    - 라이브러리: `requests` (요청), `BeautifulSoup` (파싱), `pandas` (데이터 가공), `loguru` (로깅), `time` (지연) 등
2.  **수집 범위 및 설정**
    - **페이지 범위**: 검색 결과 또는 베스트셀러의 **1페이지부터 10페이지까지** 반복 수집
    - **페이지당 개수**: 가능한 경우 페이지당 최대 개수(예: 50개 또는 100개)로 설정
3.  **안전성 및 예외 처리**
    - **요청 간격**: 웹사이트에 과도한 부하를 주지 않도록 각 페이지 요청 사이에 **1~2초의 랜덤한 시간 간격(`time.sleep`)**을 둡니다.
    - **오류 처리**: 특정 항목을 수집하는 도중 에러가 발생할 경우(예: 태그를 찾을 수 없음), 프로그램이 중단되지 않도록 예외 처리(`try-except`)를 합니다. 해당 항목은 건너뛰고 에러 내용을 **로그로 남긴 후** 다음 항목 수집을 계속 진행합니다.
4.  **데이터 처리**
    - 수집된 리스트(List of Dicts)를 `pandas` DataFrame으로 변환 및 가공
    - 데이터프레임의 상위 5개 행(`head()`) 등을 출력하여 수집 결과 확인
5.  **저장 형식**
    - 최종 결과는 CSV 파일로 저장
    - 파일명 형식: `{YYYYMMDD}_{HHMMSS}_kyobo_books.csv`
    - 인코딩: `utf-8-sig` (한글 깨짐 방지)
6.  **로깅 (Logging)**
    - `loguru` 등을 활용하여 수집 진행 상황을 콘솔 및 파일로 출력
    - 각 페이지 수집 시작/완료 시점, 추출된 아이템 수, 에러 발생 여부 등을 로그로 남겨 수집 상태 모니터링

---

**작성 가이드:**
위 명세를 바탕으로 실제 스크래핑 코드를 작성할 수 있도록 2번 항목(URL, Headers, Payload)을 구체적으로 채워주세요.
