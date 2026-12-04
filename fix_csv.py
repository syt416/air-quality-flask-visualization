import pandas as pd

def get_quality_level(aqi):
    try:
        aqi = float(aqi)
        if aqi <= 50: return '优'
        if aqi <= 100: return '良'
        if aqi <= 150: return '轻度污染'
        if aqi <= 200: return '中度污染'
        if aqi <= 300: return '重度污染'
        return '严重污染'
    except:
        return '未知'

def fix_csv():
    print("Fixing CSV...")
    try:
        # Read with 'utf-8' and ignore errors to bypass garbled text
        df = pd.read_csv('aqi_raw.csv', encoding_errors='ignore')
        
        # Recalculate quality_level based on AQI
        df['quality_level'] = df['aqi'].apply(get_quality_level)
        
        # Save back to CSV with correct encoding
        df.to_csv('aqi_raw.csv', index=False, encoding='utf-8-sig')
        print("CSV fixed: 'quality_level' column regenerated from AQI values.")
        
    except Exception as e:
        print(f"Error fixing CSV: {e}")

if __name__ == "__main__":
    fix_csv()
