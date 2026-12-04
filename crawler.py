import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

# Configuration
BASE_URL = "http://www.tianqihoubao.com"
OUTPUT_FILE = "aqi_raw.csv"
YEARS = [2022, 2023]
# Top 30 cities (pinyin)
CITIES = [
    "beijing", "shanghai", "guangzhou", "shenzhen", "hangzhou", "chengdu", "wuhan", "nanjing", 
    "xian", "suzhou", "tianjin", "chongqing", "zhengzhou", "changsha", "hefei", "kunming", 
    "fuzhou", "jinan", "shenyang", "dalian", "qingdao", "xiamen", "ningbo", "wuxi", 
    "haerbin", "changchun", "shijiazhuang", "taiyuan", "nanning", "guiyang"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_monthly_data(city, year, month):
    url = f"{BASE_URL}/aqi/{city}-{year}{month:02d}.html"
    print(f"Fetching {url}...")
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            print(f"Failed to fetch {url}: Status {response.status_code}")
            return []
        
        # Handle encoding
        response.encoding = 'gb18030' # tianqihoubao uses gb18030/gbk
        
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table')
        if not table:
            print(f"No table found for {city} {year}-{month}")
            return []
            
        rows = table.find_all('tr')[1:] # Skip header
        data = []
        for row in rows:
            cols = row.find_all('td')
            if len(cols) < 9:
                continue
            
            # Format: Date, AQI, Quality, PM2.5, PM10, SO2, CO, NO2, O3
            record = {
                'city': city,
                'date': cols[0].get_text(strip=True),
                'aqi': cols[1].get_text(strip=True),
                'quality_level': cols[2].get_text(strip=True),
                'pm2_5': cols[3].get_text(strip=True),
                'pm10': cols[4].get_text(strip=True),
                'so2': cols[5].get_text(strip=True),
                'co': cols[6].get_text(strip=True),
                'no2': cols[7].get_text(strip=True),
                'o3': cols[8].get_text(strip=True) if len(cols) > 8 else ''
            }
            data.append(record)
        return data
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []

def run_crawler():
    all_data = []
    
    for city in CITIES:
        for year in YEARS:
            for month in range(1, 13):
                monthly_data = get_monthly_data(city, year, month)
                all_data.extend(monthly_data)
                
                # Faster crawling
                time.sleep(random.uniform(0.1, 0.3))
                
        # Save intermediate results
        df = pd.DataFrame(all_data)
        df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
        print(f"Saved {len(all_data)} records so far...")

    print("Crawling complete!")

if __name__ == "__main__":
    run_crawler()
