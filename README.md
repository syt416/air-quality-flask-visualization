# 全国城市空气质量监测分析

基于 Python 的城市空气质量数据采集、存储、清洗与可视化分析项目。通过爬虫获取历史 AQI 数据，使用 MySQL 存储，Pandas 清洗，最终由 Flask + ECharts 在网页端以地图、折线、柱状和饼图等形式呈现。

## 技术栈

- 数据采集：requests、BeautifulSoup4
- 数据处理：pandas、numpy
- 数据存储：MySQL 8.0、SQLAlchemy
- Web 框架：Flask
- 可视化：ECharts

## 项目结构

```
.
├── crawler.py          # 爬虫：采集天气后报历史 AQI，生成 aqi_raw.csv
├── aqi_raw.csv         # 爬虫产出的原始数据
├── fix_csv.py          # 修正 CSV 编码与质量等级
├── db_loader.py        # 读取 CSV，导入 MySQL 的 aqi_raw 表
├── data_processor.py   # 清洗数据，写入 aqi_cleaned 表
├── app.py              # Flask 后端，提供页面与 /api/stats 接口
├── templates/
│   └── index.html      # 前端可视化看板
├── static/
│   └── js/china.js     # ECharts 中国地图数据
├── docker-compose.yml  # MySQL 容器编排（可选）
└── requirements.txt    # 依赖清单
```

## 环境准备

1. 安装 Python 3.10+ 与 MySQL 8.0。
2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 修改 `db_loader.py`、`data_processor.py`、`app.py` 中的数据库连接配置（主机、端口、用户名、密码、库名），使其指向你自己的 MySQL。

## 运行步骤

按以下顺序执行：


# 1.（可选）重新爬取数据，生成 aqi_raw.csv
python crawler.py

# 2. 将 CSV 导入 MySQL（会自动创建数据库与 aqi_raw 表）
python db_loader.py

# 3. 清洗数据，生成 aqi_cleaned 表
python data_processor.py

# 4. 启动 Web 服务
python app.py

启动后在浏览器访问：<http://localhost:5000>

## 数据来源

- 数据网站：天气后报（http://www.tianqihoubao.com/aqi/）
- 采集范围：北京、上海、广州、深圳、杭州等城市的历史空气质量数据
- 指标：AQI、质量等级、PM2.5、PM10、SO2、CO、NO2、O3

- **免责声明**：本项目数据来自公开网站天气后报，数据版权归原网站所有；本项目仅用于课程学习与技术研究，不用于任何商业用途，如涉及版权问题请联系作者删除。仓库不直接提供数据文件。

## 可视化功能

- 中国地图：各城市平均 AQI 分布
- 折线图：北京 AQI 每日变化趋势
- 柱状图：平均 AQI 最高的城市排名
- 饼图：主要污染物均值占比
- 数据总量统计
