import requests
import pandas as pd
from loguru import logger
import time
from datetime import datetime
import os

# Configure logger
logger.add("starbucks_stores/scraper.log", rotation="10 MB")

def get_starbucks_stores():
    url = "https://www.starbucks.co.kr/store/getStore.do?r=W046V4EB3G"
    
    headers = {
        "host": "www.starbucks.co.kr",
        "origin": "https://www.starbucks.co.kr",
        "referer": "https://www.starbucks.co.kr/store/store_map.do",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
    }
    
    all_stores = []
    
    # p_sido_cd from 01 to 17
    for sido_cd in range(1, 18):
        sido_str = f"{sido_cd:02d}"
        logger.info(f"Collecting data for Sido Code: {sido_str}")
        
        payload = {
            'in_biz_cds': '0',
            'in_scodes': '0',
            'ins_lat': '37.56682',
            'ins_lng': '126.97865',
            'search_text': '',
            'p_sido_cd': sido_str,
            'p_gugun_cd': '',
            'isError': 'true',
            'in_distance': '0',
            'in_biz_cd': '',
            'iend': '1000',
            'searchType': 'C',
            'set_date': '',
            'rndCod': '3W0EX8IZPC',
            'all_store': '0',
            'T03': '0',
            'T01': '0',
            'T27': '0',
            'T12': '0',
            'T09': '0',
            'T30': '0',
            'T05': '0',
            'T22': '0',
            'T21': '0',
            'T36': '0',
            'T43': '0',
            'Z9999': '0',
            'T64': '0',
            'T66': '0',
            'P02': '0',
            'P10': '0',
            'P50': '0',
            'P20': '0',
            'P60': '0',
            'P30': '0',
            'P70': '0',
            'P40': '0',
            'P80': '0',
            'whcroad_yn': '0',
            'P90': '0',
            'P01': '0',
            'new_bool': '0'
        }
        
        try:
            response = requests.post(url, headers=headers, data=payload)
            response.raise_for_status()
            data = response.json()
            
            store_list = data.get("list", [])
            logger.info(f"Found {len(store_list)} stores for Sido {sido_str}")
            
            all_stores.extend(store_list)
            
            time.sleep(1) # Polite delay
            
        except Exception as e:
            logger.error(f"Error collecting Sido {sido_str}: {e}")

    logger.info(f"Total stores collected: {len(all_stores)}")
    
    if all_stores:
        df = pd.DataFrame(all_stores)
        
        # Save to CSV
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"starbucks_stores/{timestamp}_starbucks_stores.csv"
        
        # Check if folder exists
        os.makedirs("starbucks_stores", exist_ok=True)
        
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        logger.info(f"Saved data to {filename}")
        print(f"Data saved to {filename}")

if __name__ == "__main__":
    get_starbucks_stores()
