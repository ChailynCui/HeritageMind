import pandas as pd
import pymysql
from pathlib import Path

# ===== 1. 数据库配置 =====
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "204811sjq",
    "database": "fy",
    "charset": "utf8mb4"
}

# ===== 2. CSV 路径 =====
BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "ihchina_project_details.csv"

# ===== 3. 读取 CSV =====
df = pd.read_csv(CSV_PATH)

# ===== 4. 字段清洗与映射 =====
df["project_seq"] = df["detail_project_seq"]
df["project_code"] = df["detail_project_code"]
df["name"] = df["名称"].fillna(df["detail_title"])
df["title"] = df["detail_title"]
df["category"] = df["detail_category"]
df["publish_time"] = df["detail_publish_time"]
df["type"] = df["detail_type"]
df["region"] = df["detail_region"]
df["declare_area"] = df["detail_declare_area"]
df["protect_unit"] = df["detail_protect_unit"]
df["image"] = None
df["content"] = df["detail_content"]
df["related_news_count"] = df["detail_related_news_count"].fillna(0)
df["related_news_json"] = df["detail_related_news"]
df["view_count"] = 0

# ===== 5. 去重（推荐）=====
# df = df.drop_duplicates(subset=["project_code", "declare_area"])

# ===== 6. 需要入库的字段 =====
insert_columns = [
    "project_seq",
    "project_code",
    "name",
    "title",
    "category",
    "publish_time",
    "type",
    "region",
    "declare_area",
    "protect_unit",
    "image",
    "content",
    "related_news_count",
    "related_news_json",
    "view_count"
]

insert_df = df[insert_columns].copy()

# 先把需要默认值的字段补好
insert_df["related_news_count"] = insert_df["related_news_count"].fillna(0)
insert_df["view_count"] = insert_df["view_count"].fillna(0)

# 再把所有 NaN 转成 None，给 MySQL 用
insert_df = insert_df.astype(object).where(pd.notna(insert_df), None)

records = insert_df.to_dict(orient="records")

# ===== 7. 连接数据库 =====
conn = pymysql.connect(**DB_CONFIG)
cursor = conn.cursor()

sql = """
INSERT INTO projects (
    project_seq,
    project_code,
    name,
    title,
    category,
    publish_time,
    type,
    region,
    declare_area,
    protect_unit,
    image,
    content,
    related_news_count,
    related_news_json,
    view_count,
    created_at,
    updated_at
) VALUES (
    %(project_seq)s,
    %(project_code)s,
    %(name)s,
    %(title)s,
    %(category)s,
    %(publish_time)s,
    %(type)s,
    %(region)s,
    %(declare_area)s,
    %(protect_unit)s,
    %(image)s,
    %(content)s,
    %(related_news_count)s,
    %(related_news_json)s,
    %(view_count)s,
    NOW(),
    NOW()
)
"""

count = 0
for record in records:
    cursor.execute(sql, record)
    count += 1

conn.commit()
cursor.close()
conn.close()

print(f"导入完成，共插入 {count} 条数据。")