import requests
from bs4 import BeautifulSoup

url = "http://www.tianqihoubao.com/aqi/beijing-202301.html"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def test_encoding(enc):
    try:
        print(f"--- Testing {enc} ---")
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = enc
        soup = BeautifulSoup(response.text, 'html.parser')
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')[1:3]
            for row in rows:
                print(row.get_text(strip=True))
    except Exception as e:
        print(e)

test_encoding('utf-8')
test_encoding('gbk')
test_encoding('gb18030')
