# 알라딘(Aladin) 도서 데이터 수집 명세서

## 1. 개요

이 문서는 알라딘(https://www.aladin.co.kr)에서 도서 데이터를 수집하기 위한 기술적 명세를 정의합니다.

## 2. 타겟 URL 및 네트워크 정보

스크래핑을 수행하기 위해 브라우저 개발자 도구(F12)의 Network 탭을 분석하여 다음 정보를 기입해주세요.

### 2.1 실제 데이터를 가져오는 URL

- URL: `https://www.aladin.co.kr/shop/wbrowse.aspx?CID=351&BrowseTarget=List`
- Method: `GET` 또는 `POST`

### 2.2 Request Headers

요청 시 필요한 헤더 정보를 입력하세요. (User-Agent, Referer, Cookie 등)

```text
referer
https://www.aladin.co.kr/
sec-ch-ua
"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"
sec-ch-ua-mobile
?0
sec-ch-ua-platform
"Windows"
user-agent
Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36
```

### 2.3 Payload (Parameters)

GET 요청의 쿼리 파라미터 또는 POST 요청의 바디 데이터를 입력하세요.

- 페이지 번호 파라미터 (예: `Page`, `page_num` 등) 식별 필요
- 페이지당 출력 개수 파라미터 (예: `ViewRowCount`, `Size` 등) 식별 필요

```text
<div class="ss_book_box" itemid="375065206">
 <table width="100%" border="0" cellspacing="0" cellpadding="0">
 <tbody><tr>
 <td width="25" align="left" valign="top" style="padding-right:5px;">
 <table width="18" border="0" cellspacing="0" cellpadding="0">
 <tbody><tr><td><div style="text-align: center;">1.</div></td></tr> <tr><td><div style="text-align: center;"><input name="chkCart.K432032828" type="checkbox"></div></td></tr> </tbody></table>

 </td>
 <td width="170" align="left" valign="top">
 <table width="150" border="0" cellpadding="0" cellspacing="0">
 <tbody><tr><td style=""><div class="cover_area"><a href="https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=375065206"><div class="flipcover_out" style="height:220px;"><div class="flipcover_in"><img src="https://image.aladin.co.kr/product/37506/52/SpineShelf/K432032828_d.jpg" alt="" class="left_cover" style="height: 220px; left: -11px; transform: rotateY(-90deg) translate3d(-9px, 0px, 0px);"><img src="https://image.aladin.co.kr/product/37506/52/cover200/k432032828_1.jpg" class="front_cover" style="height: 220px;"></div></div></a></div></td></tr>
<tr><td><div class="preview_area"><a href="javascript:fn_PopUpPriview('/shop/book/wletslookViewer.aspx?ISBN=K432032828')" class="go_view2">미리보기</a></div></td></tr> </tbody></table>

 </td>
 <td width="*" align="left" valign="top">
     <table width="100%" border="0" cellspacing="0" cellpadding="0">
     <tbody><tr>
     <td width="*" valign="top">
 <div class="ss_book_list"><ul>
<li><span class="ss_ht1"><a href="/events/wevent_redirect.aspx?eventid=301176">네잎클로버 복냥이 쿠션 (대상 도서 포함 국내도서 2만 5천원 이상)</a></span><br></li><li><a href="https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=375065206" class="bo3">프롬프트 텔링</a><span class="ss_f_g2"> - 격차를 만드는 AI 소통 능력</span>&nbsp;</li>
 <li><a href="/Search/wSearchResult.aspx?AuthorSearch=로사장(김다솔)@10257590&amp;BranchType=1">로사장(김다솔)</a> (지은이) | <a href="/search/wsearchresult.aspx?PublisherSearch=%ed%95%84%eb%a6%84(Feelm)@264089&amp;BranchType=1">필름(Feelm)</a> | 2025년 10월</li><li><span class="">19,500</span>원 → <span class="ss_p2"><em>17,550원</em></span> (<span class="ss_p">10%</span>할인),  마일리지 <span class="ss_p">970</span>원</li><li><span class="star_score">9.9</span> (<a href="https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=375065206#K432032828_CommentReview">18</a>) | 세일즈포인트 :<span class="sales_point"> 34,325</span></li> </ul></div>

<div class="ss_book_list"><ul>
<li><a href="/events/wevent.aspx?EventId=211729"><div class="b_ytz_delivery">양탄자배송</div></a> <span class="ytz_time">밤 11시 <em>잠들기전 배송</em></span>&nbsp;<button type="button" onclick="FindZipByList('addInputShop_375065206'); " class="area_change_btn">지역변경</button><span id="addInputShop_375065206"></span></li><li><img src="//image.aladin.co.kr/img/search/icon_arrow.jpg"><span class="ebook_price">이 책의 전자책 :  <em>12,510</em>원</span>
                                                <a href="https://www.aladin.co.kr/shop/wproduct.aspx?ItemId=379057269" title="보러 가기" class="view_blue_btn">보러 가기</a></li></ul></div>

     </td>
     <td width="80" valign="top">
<div class="book_Rfloat_02"><div class="button_search_cart_new"><a href="/shop/wbasket.aspx?AddBook=K432032828" onclick="return SafeBasket_ListOneAddByAjax('K432032828', document.getElementById('divBasketAddResult_K432032828'), {top: 0, left: -55});">장바구니</a></div><div id="divBasketAddResult_K432032828"></div><div class="button_search_buyitnow_new"><a href="https://www.aladin.co.kr/order/worder_chk_order.aspx?CartType=4&amp;ISBN=K432032828" onclick="return QuickBuyCheck('K432032828');">바로구매</a></div><div class="Search3_Result_SafeBasketArea" isbn="K432032828" style="position: relative;"><div class="button_search_storage"><a href="javascript:void(0);">보관함</a></div> <ul class="mylist Search3_Result_SafeBasketLayer" isbn="K432032828" style="display: none;"><li><a href="javascript:void(0);" onclick="return AddSafeBasket('K432032828');">보관함</a></li><li><a href="javascript:void(0);" onclick="return AddMyList('K432032828');">마이리스트</a></li> </ul>
</div></div>
     </td>
     </tr>
     <tr>
     <td colspan="2">

     </td>
     </tr>
     </tbody></table>
 </td>
 </tr>
 </tbody></table>
 </div>
```

### 2.4 응답 예시 (Response Example)

서버로부터 받은 응답의 일부(HTML 구조 또는 JSON 포맷)를 입력하세요. 파싱할 때 참고가 됩니다.

```html
<!-- 또는 JSON -->
(여기에 응답 예시를 입력하세요)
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
- **판매지수:** 판매지수 (정수형 변환)
- **상세 정보:** 도서 상세 정보 (판형, 무게, 쪽수 등)
- **설명:** 도서에 대한 짧은 소개나 설명
- **상세 페이지 URL:** 각 도서의 상세 정보 페이지 링크

## 4. 데이터 수집 프로세스 및 요구사항

다음의 요구사항을 반영하여 코드를 작성합니다.

1.  **도구 및 라이브러리**
    - 언어: Python 3
    - 라이브러리: `requests` (요청), `BeautifulSoup` (파싱), `pandas` (데이터 가공), `loguru` (로깅), `time` (지연) 등
2.  **수집 범위 및 설정**
    - **페이지 범위**: 검색 결과의 **1페이지부터 10페이지까지** 반복 수집
    - **페이지당 개수**: URL 파라미터를 조작하여 페이지당 **120개**씩 도서가 노출되도록 설정
3.  **안전성 및 예외 처리**
    - **요청 간격**: 웹사이트에 과도한 부하를 주지 않도록 각 페이지 요청 사이에 **1~2초의 랜덤한 시간 간격(`time.sleep`)**을 둡니다.
    - **오류 처리**: 특정 항목을 수집하는 도중 에러가 발생할 경우(예: 태그를 찾을 수 없음), 프로그램이 중단되지 않도록 예외 처리(`try-except`)를 합니다. 해당 항목은 건너뛰고 에러 내용을 **로그로 남긴 후** 다음 항목 수집을 계속 진행합니다.
4.  **데이터 처리**
    - 수집된 리스트(List of Dicts)를 `pandas` DataFrame으로 변환 및 가공
    - 데이터프레임의 상위 5개 행(`head()`) 등을 출력하여 수집 결과 확인
5.  **저장 형식**
    - 최종 결과는 CSV 파일로 저장
    - 파일명 형식: `aladin_books_{YYYYMMDD}_{HHMMSS}.csv`
    - 인코딩: `utf-8-sig` (한글 깨짐 방지)
6.  **로깅 (Logging)**
    - `loguru` 등을 활용하여 수집 진행 상황을 콘솔 및 파일로 출력
    - 각 페이지 수집 시작/완료 시점, 추출된 아이템 수, 에러 발생 여부 등을 로그로 남겨 수집 상태 모니터링

---

**작성 가이드:**
위 명세를 바탕으로 실제 스크래핑 코드를 작성할 수 있도록 2번 항목(URL, Headers, Payload)을 구체적으로 채워주세요.
