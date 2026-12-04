import os
import pandas as pd
from sqlalchemy import create_engine, text

# Configuration
DB_USER = 'root'
DB_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'root')  # 密码从环境变量 MYSQL_PASSWORD 读取，不要硬编码
DB_HOST = '127.0.0.1'
DB_PORT = '3306'  # 原值 3307；本机 MySQL 实际运行在 3306
DB_NAME = 'air_quality'  # 原值 job_market；改成你自己的库名

def clean_numeric(val):
    if pd.isna(val):
        return None
    try:
        # Remove whitespace and non-numeric chars if any (though usually clean from this site)
        return float(str(val).strip())
    except:
        return None

def process_data():
    connection_string = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    
    print("Reading raw AQI data from MySQL...")
    try:
        df = pd.read_sql("SELECT * FROM aqi_raw", engine)
    except Exception as e:
        print("Table aqi_raw not found. Run db_loader.py first.")
        return

    print(f"Original record count: {len(df)}")
    
    # 1. Remove duplicates
    df.drop_duplicates(inplace=True)
    
    # 2. Clean numeric columns
    numeric_cols = ['aqi', 'pm2_5', 'pm10', 'so2', 'co', 'no2', 'o3']
    for col in numeric_cols:
        df[col] = df[col].apply(clean_numeric)
    
    # 3. Handle missing values - drop rows with missing AQI
    df.dropna(subset=['aqi'], inplace=True)
    
    # 4. Standardize Date
    df['date'] = pd.to_datetime(df['date'])
    
    print(f"Count after cleaning: {len(df)}")
    
    # 5. Save to new table
    print("Saving processed data to 'aqi_cleaned' table...")
    df.to_sql('aqi_cleaned', con=engine, if_exists='replace', index=False)
    print("Data processing complete.")

if __name__ == "__main__":
    process_data()
