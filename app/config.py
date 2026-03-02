import os

# 基础配置
class Config:
    SECRET_KEY = os.urandom(24)  # 随机生成密钥
    SESSION_TYPE = 'filesystem'  # Session存储方式
    SESSION_PERMANENT = False    # Session不永久有效
    PERMANENT_SESSION_LIFETIME = 3600  # Session有效期1小时

# 数据库配置（修改password为你的MySQL密码）
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '123456',  # 必须改！比如123456
    'db': 'tablet_sales_db',
    'charset': 'utf8mb4',
    'cursorclass': None  # 后续在连接时指定
}