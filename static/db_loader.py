import os
import pandas as pd
from sqlalchemy import create_engine, text

# Configuration
DB_USER = 'root'
DB_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'root')  # 密码从环境变量 MYSQL_PASSWORD 读取，不要硬编码
DB_HOST = '127.0.0.1'
DB_PORT = '3306'  # 原值 3307；本机 MySQL 实际运行在 3306
DB_NAME = 'air_quality'  # 原值 job_market；改成你自己的库名
CSV_FILE = 'aqi_raw.csv'

def load_data():
    connection_string = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)

    try:
        # Create database if not exists
        temp_engine = create_engine(f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}")
        with temp_engine.connect() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}"))
            print(f"Database {DB_NAME} checked/created.")

        # Read CSV
        print("Reading CSV file...")
        try:
            df = pd.read_csv(CSV_FILE)
        except FileNotFoundError:
            print("CSV file not found yet. Crawler might still be running.")
            return

        # Write to MySQL
        print("Writing to MySQL...")
        # Use a new table 'aqi_raw'
        df.to_sql('aqi_raw', con=engine, if_exists='replace', index=False)
        print(f"Successfully loaded {len(df)} records into 'aqi_raw' table.")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    load_data()
