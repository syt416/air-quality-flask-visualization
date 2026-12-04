import pandas as pd
import random
from faker import Faker
import datetime

fake = Faker('zh_CN')

# Configuration
NUM_RECORDS = 12000  # Generate more than 10k to allow for cleaning
OUTPUT_FILE = 'raw_job_data.csv'

# Constants for generation
CITIES = ['北京', '上海', '广州', '深圳', '杭州', '成都', '武汉', '南京', '西安', '苏州']
ROLES = ['数据分析师', '大数据开发工程师', 'Python开发工程师', 'Java开发工程师', '算法工程师', '机器学习工程师', '数据挖掘工程师', 'ETL工程师']
COMPANIES = ['腾讯', '阿里巴巴', '字节跳动', '百度', '美团', '京东', '网易', '滴滴', '快手', '华为', '小米', '拼多多']
# Add some random suffixes to company names to make them unique-ish
COMPANY_SUFFIXES = ['科技', '网络', '信息', '数据', '技术']

EXPERIENCE_LEVELS = ['应届生', '1-3年', '3-5年', '5-10年', '10年以上', '经验不限']
EDUCATION_LEVELS = ['大专', '本科', '硕士', '博士', '学历不限']

SKILLS_POOL = ['Python', 'Java', 'SQL', 'Hadoop', 'Spark', 'Hive', 'Flink', 'Kafka', 'Tableau', 'Excel', 'Machine Learning', 'Deep Learning', 'TensorFlow', 'Pytorch', 'Linux', 'Docker', 'Kubernetes']

def generate_salary(role, city):
    base = 10
    if city in ['北京', '上海', '深圳', '杭州']:
        base += 5
    if '大数据' in role or '算法' in role:
        base += 5
    
    min_sal = random.randint(base, base + 20)
    max_sal = min_sal + random.randint(5, 20)
    return f"{min_sal}k-{max_sal}k"

def generate_data():
    data = []
    print(f"Generating {NUM_RECORDS} records...")
    
    for _ in range(NUM_RECORDS):
        city = random.choice(CITIES)
        role = random.choice(ROLES)
        
        # Introduce some dirty data (missing values)
        if random.random() < 0.05:
            salary = None
        else:
            salary = generate_salary(role, city)
            
        company_name = fake.company()
        
        # Introduce duplicates
        if len(data) > 0 and random.random() < 0.02:
            data.append(data[-1].copy())
            continue

        record = {
            'job_title': role,
            'company': company_name,
            'city': city,
            'salary': salary,
            'experience': random.choice(EXPERIENCE_LEVELS),
            'education': random.choice(EDUCATION_LEVELS),
            'skills': ','.join(random.sample(SKILLS_POOL, k=random.randint(2, 5))),
            'publish_date': fake.date_between(start_date='-1y', end_date='today').strftime('%Y-%m-%d')
        }
        data.append(record)
        
    df = pd.DataFrame(data)
    df.to_csv(OUTPUT_FILE, index=False, encoding='utf-8-sig')
    print(f"Data saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_data()
