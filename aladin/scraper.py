import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from loguru import logger
from datetime import datetime
import re
import os

# 로깅 설정
logger.add("analysis/{time:YYMMDD_HHmmss}_scraping.log", rotation="10 MB", level="INFO")

def get_headers():
    return {
        "Referer": "https://www.aladin.co.kr/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
    }

def clean_text(text):
    if text:
        return text.strip()
    return ""

def extract_number(text):
    if not text:
        return 0
    # 쉼표 제거 후 숫자만 추출
    try:
        return int(re.sub(r'[^\d]', '', text))
    except:
        return 0

def parse_book_item(book_box):
    try:
        # 제목 및 링크
        title_tag = book_box.select_one("a.bo3")
        if not title_tag:
            return None
        
        title = clean_text(title_tag.text)
        link = title_tag.get('href')
        
        # 상세 정보 (저자, 출판사, 발행일)
        # 보통 3번째 li 태그에 정보가 있음 (인덱스 2)
        book_info_li = book_box.select("div.ss_book_list > ul > li")
        
        author, publisher, pub_date = "", "", ""
        
        # li 태그들을 순회하며 저자/출판사 정보가 있는 li 찾기 (보통 '|' 문자가 포함됨)
        for li in book_info_li:
            if '|' in li.text and '지은이' in li.text:
                info_text = li.text
                parts = info_text.split('|')
                if len(parts) >= 3:
                    author = clean_text(parts[0])
                    publisher = clean_text(parts[1])
                    pub_date = clean_text(parts[2])
                break
        
        # 가격 정보
        price_tag = book_box.select_one("span.ss_p2 em")
        price = extract_number(price_tag.text) if price_tag else 0
        
        # 정가 정보 (원가)
        original_price_tag = book_box.select_one("span > strike") # 보통 strike 태그 안에 있음, 없을 수도 있음
        # 정확한 정가 태그가 없으면 li에서 찾거나 생략. 여기서는 'span' 안의 텍스트 파싱 시도
        # 예시: <span class="">19,500</span>원 -> ...
        # 간단히 span의 첫번째 텍스트 노드를 가져오는 방식 시도 (구조가 복잡할 수 있음)
        original_price = 0
        # 가격이 있는 li 태그 찾기
        for li in book_info_li:
            if '원' in li.text and '->' in li.text:
                 # "19,500원 -> 17,550원" 형태
                 try:
                     original_price_str = li.text.split('->')[0]
                     original_price = extract_number(original_price_str)
                 except:
                     pass
                 break

        # 판매지수
        sales_point_tag = book_box.select_one("span.sales_point")
        sales_index = extract_number(sales_point_tag.text) if sales_point_tag else 0
        
        # 리뷰 수
        # 리뷰는 star_score 뒤의 a 태그에 있거나 없을 수 있음
        review_count = 0
        # review_tag = book_box.select_one("a[href*='CommentReview']") # 이 방식은 href가 동적일 수 있음
        # "100자평(5)" 또는 그냥 숫자만 있는 a태그 찾기
        # star_score 클래스 옆의 태그 확인
        star_score_tag = book_box.select_one("span.star_score")
        if star_score_tag:
            next_a = star_score_tag.find_next("a")
            if next_a and extract_number(next_a.text) > 0: # 숫자가 있다면 리뷰수로 추정
                review_count = extract_number(next_a.text)

        # 설명 (보통 제목 바로 밑이나 뒤에 있음, 여기서는 생략하거나 title_tag의 부모 다음 요소 확인)
        # 명세에는 '설명'이 있으나 리스트 페이지에서는 보통 '부제' 정도만 나옴.
        # title_tag 옆의 span.ss_f_g2 가 부제/설명 역할
        desc_tag = book_box.select_one("span.ss_f_g2")
        description = clean_text(desc_tag.text) if desc_tag else ""

        return {
            "title": title,
            "author": author,
            "publisher": publisher,
            "pub_date": pub_date,
            "original_price": original_price,
            "price": price,
            "sales_index": sales_index,
            "review_count": review_count,
            "description": description,
            "link": link
        }

    except Exception as e:
        logger.error(f"Error parsing book item: {e}")
        return None

def main():
    base_url = "https://www.aladin.co.kr/shop/wbrowse.aspx"
    cid = 351 # 컴퓨터/모바일
    books = []
    
    start_page = 1
    end_page = 10
    page_size = 120

    logger.info(f"Starting scraping from page {start_page} to {end_page}...")

    for page in range(start_page, end_page + 1):
        try:
            logger.info(f"Fetching page {page}...")
            
            # 파라미터 설정
            params = {
                "CID": cid,
                "BrowseTarget": "List",
                "ViewRowsCount": page_size,
                "ViewType": "Detail", # 리스트형 보기
                "SortOrder": 2, # 인기순 (기본값인듯)
                "page": page
            }
            
            response = requests.get(base_url, headers=get_headers(), params=params)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # 도서 리스트 박스 추출
            # ss_book_box 클래스를 가진 div들을 찾음
            book_boxes = soup.select("div.ss_book_box")
            
            if not book_boxes:
                logger.warning(f"No books found on page {page}. Stopping.")
                break
                
            logger.info(f"Found {len(book_boxes)} books on page {page}.")
            
            for box in book_boxes:
                book_data = parse_book_item(box)
                if book_data:
                    books.append(book_data)
            
            # 딜레이
            sleep_time = random.uniform(1, 2)
            time.sleep(sleep_time)
            
        except Exception as e:
            logger.error(f"Error processing page {page}: {e}")
            continue

    # 데이터프레임 생성 및 저장
    if books:
        df = pd.DataFrame(books)
        
        # analysis 폴더가 없으면 생성
        output_dir = "analysis"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 간단한 전처리 (저자 정보에서 괄호 등 제거는 필요 시 수행)
        
        current_time = datetime.now().strftime("%y%m%d_%H%M%S")
        filename = os.path.join(output_dir, f"{current_time}_aladin_books.csv")
        
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        logger.info(f"Scraping completed. {len(df)} books saved to {filename}")
        
        print("\n--- Scraped Data Preview ---")
        print(df.head())
    else:
        logger.warning("No data scraped.")

if __name__ == "__main__":
    main()
