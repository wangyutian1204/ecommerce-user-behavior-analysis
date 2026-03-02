import pymysql
from pymysql.err import OperationalError
from app.config import DB_CONFIG

def get_db_connection():
    """获取数据库连接（统一封装，避免循环导入）"""
    try:
        conn = pymysql.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            db=DB_CONFIG['db'],
            charset=DB_CONFIG['charset'],
            cursorclass=pymysql.cursors.DictCursor  # 返回字典格式
        )
        return conn
    except OperationalError as e:
        print(f"数据库连接失败：{str(e)}")
        return None