import os
from flask import Flask, render_template, jsonify
from sqlalchemy import create_engine, text
import pandas as pd

app = Flask(__name__)

# Configuration
DB_USER = 'root'
DB_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'root')  # 密码从环境变量 MYSQL_PASSWORD 读取，不要硬编码
DB_HOST = '127.0.0.1'
DB_PORT = '3306'  # 原值 3307；本机 MySQL 实际运行在 3306
DB_NAME = 'air_quality'  # 原值 job_market；改成你自己的库名

def get_db_connection():
    connection_string = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_string)
    return engine

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def get_stats():
    engine = get_db_connection()
    
    # 1. Map Data: Latest AQI for each city (using average of 2023 for simplicity or max)
    # Let's use average AQI for the whole year to show general quality
    map_df = pd.read_sql("SELECT city, AVG(aqi) as avg_aqi FROM aqi_cleaned GROUP BY city", engine)
    # Map city names to Chinese for ECharts map (pinyin to hanzi mapping needed or data already has it?)
    # The crawler gets pinyin city names in URL but Chinese in table? 
    # Let's check crawler. The crawler extracts from table, which usually has Chinese names?
    # Actually crawler.py puts 'city' as the pinyin from the loop. 
    # We need a mapping or update crawler to save Chinese name. 
    # For now, let's assume we map it here or frontend.
    
    # Simple mapping for top cities
    city_map = {
        'beijing': '北京', 'shanghai': '上海', 'guangzhou': '广州', 'shenzhen': '深圳',
        'hangzhou': '杭州', 'chengdu': '成都', 'wuhan': '武汉', 'nanjing': '南京',
        'xian': '西安', 'suzhou': '苏州', 'tianjin': '天津', 'chongqing': '重庆',
        'zhengzhou': '郑州', 'changsha': '长沙', 'hefei': '合肥', 'kunming': '昆明',
        'fuzhou': '福州', 'jinan': '济南', 'shenyang': '沈阳', 'dalian': '大连',
        'qingdao': '青岛', 'xiamen': '厦门', 'ningbo': '宁波', 'wuxi': '无锡',
        'haerbin': '哈尔滨', 'changchun': '长春', 'shijiazhuang': '石家庄', 'taiyuan': '太原',
        'nanning': '南宁', 'guiyang': '贵阳'
    }
    # Coordinates for top 30 cities
    CITY_COORDINATES = {
        'beijing': [116.4074, 39.9042], 'shanghai': [121.4737, 31.2304], 'guangzhou': [113.2644, 23.1291],
        'shenzhen': [114.0859, 22.547], 'hangzhou': [120.1551, 30.2741], 'chengdu': [104.0668, 30.5728],
        'wuhan': [114.3054, 30.5931], 'nanjing': [118.7969, 32.0603], 'xian': [108.9398, 34.3416],
        'suzhou': [120.5853, 31.2989], 'tianjin': [117.2008, 39.0842], 'chongqing': [106.5516, 29.5630],
        'zhengzhou': [113.6253, 34.7466], 'changsha': [112.9388, 28.2282], 'hefei': [117.2272, 31.8206],
        'kunming': [102.8329, 24.8801], 'fuzhou': [119.2965, 26.0745], 'jinan': [117.1198, 36.6512],
        'shenyang': [123.4315, 41.8057], 'dalian': [121.6147, 38.9140], 'qingdao': [120.3826, 36.0671],
        'xiamen': [118.0894, 24.4798], 'ningbo': [121.5503, 29.8749], 'wuxi': [120.3119, 31.4912],
        'haerbin': [126.5349, 45.8038], 'changchun': [125.3235, 43.8171], 'shijiazhuang': [114.5149, 38.0428],
        'taiyuan': [112.5489, 37.8706], 'nanning': [108.3661, 22.8172], 'guiyang': [106.6302, 26.6477]
    }
    
    map_data = []
    for _, row in map_df.iterrows():
        city_key = row['city']
        c_name = city_map.get(city_key, city_key)
        coords = CITY_COORDINATES.get(city_key)
        if coords:
            # ECharts scatter expects value: [lon, lat, value]
            map_data.append({
                'name': c_name, 
                'value': coords + [round(row['avg_aqi'])]
            })

    # 2. Trend: Daily AQI trend for Beijing (example)
    trend_df = pd.read_sql("SELECT date, aqi FROM aqi_cleaned WHERE city='beijing' ORDER BY date", engine)
    trend_data = {
        'dates': trend_df['date'].dt.strftime('%Y-%m-%d').tolist(),
        'aqi': trend_df['aqi'].tolist()
    }
    
    # 3. Top 10 Polluted Cities
    top_df = pd.read_sql("SELECT city, AVG(aqi) as avg_aqi FROM aqi_cleaned GROUP BY city ORDER BY avg_aqi DESC LIMIT 10", engine)
    bar_data = {
        'cities': [city_map.get(c, c) for c in top_df['city']],
        'values': [round(v) for v in top_df['avg_aqi']]
    }
    
    # 4. Composition: Average Pollutants for all cities
    comp_df = pd.read_sql("SELECT AVG(pm2_5) as pm25, AVG(pm10) as pm10, AVG(so2) as so2, AVG(no2) as no2, AVG(o3) as o3 FROM aqi_cleaned", engine)
    comp_data = [
        {'name': 'PM2.5', 'value': round(comp_df['pm25'][0], 1)},
        {'name': 'PM10', 'value': round(comp_df['pm10'][0], 1)},
        {'name': 'SO2', 'value': round(comp_df['so2'][0], 1)},
        {'name': 'NO2', 'value': round(comp_df['no2'][0], 1)},
        {'name': 'O3', 'value': round(comp_df['o3'][0], 1)}
    ]

    # 5. Total Count
    count_df = pd.read_sql("SELECT COUNT(*) as count FROM aqi_cleaned", engine)
    total_count = int(count_df['count'][0])

    return jsonify({
        'map_data': map_data,
        'trend_data': trend_data,
        'bar_data': bar_data,
        'comp_data': comp_data,
        'total_count': total_count
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
