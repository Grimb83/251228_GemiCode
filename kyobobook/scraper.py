import requests
import pandas as pd
import time
import random
from loguru import logger
from datetime import datetime
import os
import json

# 설정
OUTPUT_DIR = os.path.join("kyobobook", "analysis")
CATEGORY_ID = "330143"
DIVISION_CODE = "KOR"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 파일명 생성
now = datetime.now()
filename = f"{now.strftime('%Y%m%d')}_{now.strftime('%H%M%S')}_kyobo_books.csv"
output_path = os.path.join(OUTPUT_DIR, filename)

# 로거 설정
logger.add(os.path.join(OUTPUT_DIR, "scraping_{time}.log"), rotation="10 MB")

# 헤더
headers = {
    "referer": f"https://product.kyobobook.co.kr/category/{DIVISION_CODE}/{CATEGORY_ID}",
    "sec-ch-ua": '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
}

def get_books(page):
    url = "https://product.kyobobook.co.kr/api/gw/pdt/category/all"
    params = {
        "page": page,
        "per": 20,
        "saleCmdtDvsnCode": DIVISION_CODE,
        "saleCmdtClstCode": CATEGORY_ID,
        "isEvent": "false",
        "isPackage": "false",
        "isMDPicked": "false",
        "sort": "sale" # 판매량순으로 변경
    }

    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        
        # 디버깅을 위해 첫 페이지 첫 아이템의 키 구조 로깅 (최초 1회만)
        if page == 1 and data.get("data", {}).get("itemList", []): 
             # itemList일지 tabContents일지 확실치 않으므로 확인 필요. 명세서엔 tabContents라고 되어 있음.
             pass
        
        # 교보문고 API 구조는 보통 data > itemList 형태이거나 data > tabContents 형태임.
        # 명세서 예시에 tabContents라고 되어 있으니 우선 확인.
        result_data = data.get("data", {})
        
        # tabContents가 없으면 itemList 등 다른 키 확인
        items = result_data.get("tabContents", [])
        if not items:
            items = result_data.get("itemList", [])
            
        return items
    except Exception as e:
        logger.error(f"Page {page} request failed: {e}")
        return []

def parse_book(item):
    try:
        # 필드 매핑
        title = item.get("cmdtName", "")
        
        # 저자 (리스트일 경우 처리)
        authors = item.get("chrcName", "")
            
        publisher = item.get("pbcmName", "")
        pub_date = item.get("rlseDate", "")
        
        price_origin = item.get("price", 0)
        price_sale = item.get("sapr", 0)
        
        # 리뷰 수 및 평점 (복수 키 확인)
        review_count = item.get("revwCont") or item.get("whlRevwCont") or 0
        rating = item.get("revwRvgr") or item.get("revwRvgrAvg") or 0.0
        
        # 판매지수/순위
        # productInfo 내에 더 자세한 정보가 있을 수 있음
        product_info = item.get("productInfo", {})
        sales_index = item.get("saleCmdtClstSeq") or product_info.get("saleCmdtClstSeq") or 0
        
        sale_cmdt_id = item.get("saleCmdtId", "")
        detail_url = f"https://product.kyobobook.co.kr/detail/{sale_cmdt_id}" if sale_cmdt_id else ""
        
        # 페이지수 (API 리스트 응답에 보통 없음, 명세에 있으므로 키만 둠)
        pages = item.get("pages", "") # 실제 키 확인 불가, 공란

        return {
            "제목": title,
            "저자": authors,
            "출판사": publisher,
            "발행일": pub_date,
            "정가": price_origin,
            "판매가": price_sale,
            "리뷰 수": review_count,
            "평점": rating,
            "페이지수": pages,
            "판매지수/순위": sales_index,
            "상세 페이지 URL": detail_url
        }
    except Exception as e:
        logger.error(f"Error parsing item: {e}")
        return None

def main():
    all_books = []
    
    # 명세서: 1페이지부터 10페이지까지
    for page in range(1, 11):
        logger.info(f"Scraping page {page}...")
        
        items = get_books(page)
        
        if not items:
            logger.warning(f"No items found on page {page}. Stopping.")
            break
            
        logger.info(f"Found {len(items)} items on page {page}.")
        
        # 첫 번째 아이템 구조 확인용 로그 (개발 단계)
        if page == 1 and items:
            logger.debug(f"First item full data: {json.dumps(items[0], ensure_ascii=False)}")
            logger.debug(f"First item keys: {items[0].keys()}")

        for item in items:
            book = parse_book(item)
            if book:
                all_books.append(book)
        
        # Random sleep
        sleep_time = random.uniform(1, 2)
        time.sleep(sleep_time)

    if all_books:
        df = pd.DataFrame(all_books)
        df.to_csv(output_path, index=False, encoding="utf-8-sig")
        logger.success(f"Saved {len(df)} books to {output_path}")
        print(df.head())
    else:
        logger.warning("No books collected.")

if __name__ == "__main__":
    main()
