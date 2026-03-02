from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from app.db import get_db_connection

# 蓝图名称唯一：auth
bp = Blueprint('auth', __name__)


# 登录页面
@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        # 空值校验
        if not username or not password:
            return render_template('login.html', error="用户名/密码不能为空")

        # 数据库连接
        conn = get_db_connection()
        if not conn:
            return render_template('login.html', error="数据库连接失败")

        try:
            with conn.cursor() as cursor:
                # 验证用户（密码MD5加密）
                sql = "SELECT * FROM tb_user WHERE user_name=%s AND password=MD5(%s)"
                cursor.execute(sql, (username, password))
                user = cursor.fetchone()

                if user:
                    # 写入Session
                    session['user_id'] = user['user_id']
                    session['user_name'] = user['user_name']
                    session['role'] = user['role']
                    return redirect(url_for('auth.dashboard'))
                else:
                    return render_template('login.html', error="用户名或密码错误")
        finally:
            conn.close()
    return render_template('login.html')


# 首页（仪表盘）
@bp.route('/dashboard')
def dashboard():
    # 登录校验
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    # 数据库连接
    conn = get_db_connection()
    if not conn:
        return "数据库连接失败，请联系管理员"

    try:
        with conn.cursor() as cursor:
            # 统计核心数据
            cursor.execute("SELECT COUNT(*) AS customer_count FROM tb_customer")
            customer_count = cursor.fetchone()['customer_count'] or 0

            cursor.execute("SELECT COUNT(*) AS product_count FROM tb_product")
            product_count = cursor.fetchone()['product_count'] or 0

            cursor.execute("SELECT COUNT(*) AS order_count FROM tb_order")
            order_count = cursor.fetchone()['order_count'] or 0

            cursor.execute("SELECT SUM(total_amount) AS total_sales FROM tb_order")
            total_sales = cursor.fetchone()['total_sales'] or 0

            # 最近10条订单
            cursor.execute("""
                SELECT o.order_id, c.customer_name, o.order_date, o.total_amount, o.order_status
                FROM tb_order o
                LEFT JOIN tb_customer c ON o.customer_id = c.customer_id
                ORDER BY o.order_date DESC LIMIT 10
            """)
            recent_orders = cursor.fetchall()
    finally:
        conn.close()

    return render_template('index.html',
                           user_name=session['user_name'],
                           role=session['role'],
                           customer_count=customer_count,
                           product_count=product_count,
                           order_count=order_count,
                           total_sales=total_sales,
                           recent_orders=recent_orders)


# 退出登录
@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))