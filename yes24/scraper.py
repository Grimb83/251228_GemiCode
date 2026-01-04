import time  # 시간 지연을 주기 위해 사용하는 모듈 (서버 부하 방지용)
import random  # 임의의 시간 지연을 위해 랜덤 숫자를 생성하는 모듈
from datetime import datetime  # 현재 시간을 가져와서 파일명에 사용하기 위한 모듈
import requests  # 웹 서버에 HTTP 요청을 보내고 응답을 받기 위한 라이브러리
import pandas as pd  # 데이터를 표(DataFrame) 형태로 다루고 CSV로 저장하기 위한 라이브러리
from bs4 import BeautifulSoup  # HTML 코드를 파싱하여 원하는 데이터를 추출하기 위한 라이브러리
from loguru import logger  # 프로그램 실행 과정과 에러를 기록(로깅)하기 위한 라이브러리
import re  # 정규표현식 모듈 추가

# 로깅 설정: 로그 파일을 'yes24' 폴더에 생성하고, 10MB가 넘으면 새로운 파일로 교체합니다.
logger.add("yes24/scraping_{time}.log", rotation="10 MB", level="INFO")

def scrape_yes24_books():
    """
    YES24 도서 목록을 수집하여 CSV로 저장하는 함수입니다.
    """
    
    # 데이터를 요청할 기본 URL입니다. (네트워크 탭에서 확인한 API 엔드포인트)
    base_url = "https://www.yes24.com/product/category/CategoryProductContents"
    
    # 웹 브라우저인 척 서버를 속이기 위한 헤더 정보입니다. (봇 차단 방지)
    headers = {
        "host": "www.yes24.com",  # 요청을 보내는 대상 호스트
        "referer": "https://www.yes24.com/product/category/display/001001003032",  # 이 요청이 어디서 왔는지 알려주는 주소
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",  # 브라우저 정보
        "x-requested-with": "XMLHttpRequest",  # AJAX 요청임을 명시
        "accept": "*/*"  # 모든 타입의 응답을 허용
    }

    # 수집 범위를 설정합니다.
    start_page = 1    # 수집 시작 페이지
    end_page = 10     # 수집 종료 페이지
    page_size = 120   # 한 페이지당 가져올 도서 개수
    disp_no = "001001003032" # 수집할 카테고리 번호 (IT 모바일 등)

    all_books = []  # 수집된 도서 정보를 저장할 리스트

    # 수집 시작을 알리는 로그를 출력합니다.
    logger.info(f"데이터 수집 시작: {start_page}페이지 ~ {end_page}페이지 (페이지당 {page_size}개)")

    # 1페이지부터 10페이지까지 반복하며 데이터를 수집합니다.
    for page in range(start_page, end_page + 1):
        try:
            # 서버에 보낼 요청 파라미터(Query String)를 구성합니다.
            params = {
                "dispNo": disp_no,        # 카테고리 번호
                "order": "SINDEX_ONLY",   # 정렬 기준 (판매량 순 등)
                "addOptionTp": "0",       # 추가 옵션 (기본값)
                "page": str(page),        # 현재 페이지 번호
                "size": str(page_size),   # 페이지당 아이템 수
                "statGbYn": "N",          # 상태 구분 (기본값)
                "viewMode": "",           # 뷰 모드
                "_options": "",           # 기타 옵션
                "directDelvYn": "",       # 바로 배송 여부
                "usedTp": "0",            # 중고 여부 (0: 새책)
                "elemNo": "0",            # 요소 번호
                "elemSeq": "0",           # 요소 순서
                "seriesNumber": "0"
            }

            logger.info(f"[{page}페이지] 요청 중...")
            
            # 설정한 URL, 헤더, 파라미터로 GET 요청을 보냅니다. (타임아웃 10초)
            response = requests.get(base_url, headers=headers, params=params, timeout=10)
            
            # 응답 코드가 200(성공)이 아니면 에러 로그를 남기고 다음 페이지로 넘어갑니다.
            if response.status_code != 200:
                logger.error(f"[{page}페이지] 요청 실패. Status Code: {response.status_code}")
                continue

            # 응답받은 텍스트(HTML)를 BeautifulSoup을 이용해 파싱 가능한 객체로 변환합니다.
            soup = BeautifulSoup(response.text, "html.parser")
            
            # HTML 내에서 'div.itemUnit' 선택자에 해당하는 모든 요소를 찾습니다. (각 도서 아이템)
            items = soup.select("div.itemUnit")
            
            # 만약 찾은 항목이 없다면 경고 로그를 남기고 다음 페이지로 넘어갑니다.
            if not items:
                logger.warning(f"[{page}페이지] 수집된 항목이 없습니다.")
                # 디버깅을 위해 응답 내용의 일부를 로그에 남깁니다.
                logger.debug(f"응답 내용 일부: {response.text[:500]}")
                continue
                
            logger.info(f"[{page}페이지] {len(items)}개 항목 발견. 데이터 추출 시작.")

            # 찾은 각 도서 아이템에서 필요한 정보를 추출합니다.
            for item in items:
                try:
                    # 제목 추출: 'a' 태그 중 클래스가 'gd_name'인 요소 찾기
                    title_tag = item.select_one("a.gd_name")
                    # 태그가 있으면 텍스트 공백 제거 후 가져오기, 없으면 빈 문자열
                    title = title_tag.text.strip() if title_tag else ""

                    # 저자 추출: 'span.info_auth' 내부의 'a' 태그 찾기
                    author_tag = item.select_one("span.info_auth > a")
                    author = author_tag.text.strip() if author_tag else ""
                    # 'a' 태그가 없으면 'span.info_auth' 전체 텍스트에서 추출 시도
                    if not author:
                        auth_span = item.select_one("span.info_auth")
                        author = auth_span.text.strip() if auth_span else ""

                    # 가격 추출: 'strong.txt_num' 내부의 'em.yes_b' 태그 찾기 (판매가)
                    price_tag = item.select_one("strong.txt_num > em.yes_b")
                    # 쉼표(,)를 제거하고 정수형으로 변환
                    price_str = price_tag.text.strip().replace(",", "") if price_tag else "0"
                    price = int(price_str) if price_str.isdigit() else 0

                    # 출판사 추출
                    pub_tag = item.select_one("span.info_pub > a")
                    publisher = pub_tag.text.strip() if pub_tag else ""

                    # 발행일 추출
                    date_tag = item.select_one("span.info_date")
                    pub_date = date_tag.text.strip() if date_tag else ""

                    # --- 추가된 부분 시작 ---

                    # 리뷰 수 추출
                    # span.rating_count > a > em.txC_blue
                    review_tag = item.select_one("span.rating_count > a > em.txC_blue")
                    if review_tag:
                        review_str = review_tag.text.strip().replace(",", "")
                        review_count = int(review_str) if review_str.isdigit() else 0
                    else:
                        review_count = 0

                    # 판매지수 추출
                    # span.saleNum (예: "판매지수 123,456" 텍스트)
                    sale_index_tag = item.select_one("span.saleNum")
                    if sale_index_tag:
                        # 숫자만 추출
                        sale_idx_str = re.sub(r'[^0-9]', '', sale_index_tag.text)
                        sales_index = int(sale_idx_str) if sale_idx_str else 0
                    else:
                        sales_index = 0

                    # 할인율 계산
                    # 정가(list_price)를 찾아서 (정가 - 판매가) / 정가 * 100
                    # 정가 태그: span.info_price > span.txt_num > strike (취소선 그어진 가격)
                    list_price_tag = item.select_one("span.info_price > span.txt_num > strike")
                    if list_price_tag:
                        list_price_str = list_price_tag.text.strip().replace(",", "").replace("원", "")
                        list_price = int(list_price_str) if list_price_str.isdigit() else 0
                    else:
                        list_price = 0

                    if list_price > 0 and price > 0:
                        discount_rate = round((list_price - price) / list_price * 100)
                    else:
                        discount_rate = 0

                    # --- 추가된 부분 끝 ---

                    # 제목이 존재하는 경우에만 리스트에 추가합니다.
                    if title: 
                        book_info = {
                            "title": title,
                            "author": author,
                            "price": price,
                            "publisher": publisher,
                            "pub_date": pub_date,
                            "review_count": review_count,  # 추가
                            "sales_index": sales_index,    # 추가
                            "discount_rate": discount_rate # 추가
                        }
                        all_books.append(book_info)
                    else:
                        logger.debug("제목을 찾을 수 없는 항목 건너뜀")

                except Exception as e:
                    # 개별 항목 파싱 중 에러가 발생하면 로그를 남기고 다음 항목으로 넘어갑니다.
                    logger.error(f"항목 파싱 중 오류 발생: {e}")
                    continue

            
            # 서버에 과부하를 주지 않기 위해 1초에서 2초 사이의 랜덤한 시간만큼 대기합니다.
            sleep_time = random.uniform(1, 2)
            time.sleep(sleep_time)

        except Exception as e:
            # 페이지 처리 중 치명적인 오류가 발생하면 로그를 남기고 다음 페이지로 넘어갑니다.
            logger.critical(f"[{page}페이지] 처리 중 치명적 오류 발생: {e}")
            continue

    # 모든 페이지 수집이 끝나면 결과를 저장합니다.
    if all_books:
        # 리스트를 판다스 DataFrame으로 변환합니다.
        df = pd.DataFrame(all_books)
        
        # 상위 5개 데이터를 콘솔에 출력하여 확인합니다.
        print("\n수집 결과 미리보기:")
        print(df.head())
        
        # 현재 시간을 'YYYYMMDD_HHMMSS' 형식으로 가져옵니다.
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # DataFrame을 CSV 파일로 저장합니다. 파일명에 타임스탬프를 포함합니다.
        output_file = f"yes24/yes24_books_{timestamp}.csv"
        df.to_csv(output_file, index=False, encoding="utf-8-sig")
        
        logger.info(f"총 {len(df)}개 도서 정보 수집 완료. '{output_file}' 저장 됨.")
        print(f"\n수집 완료! '{output_file}' 파일을 확인하세요.")
    else:
        # 수집된 데이터가 하나도 없을 경우 경고를 출력합니다.
        logger.warning("수집된 데이터가 없습니다.")
        print("\n수집된 데이터가 없습니다. 로그를 확인하세요.")

# 스크립트가 직접 실행될 때만 함수를 호출합니다.
if __name__ == "__main__":
    scrape_yes24_books()