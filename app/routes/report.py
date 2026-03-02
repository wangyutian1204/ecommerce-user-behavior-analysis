from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from datetime import datetime, timedelta
from app.db import get_db_connection

# 蓝图名称唯一：report
bp = Blueprint('report', __name__)


# 销售报表
@bp.route('/sales')
def sales():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    # 时间范围筛选（默认近30天）
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            # 按日期统计销售额
            cursor.execute("""
                SELECT DATE(order_date) AS sale_date, SUM(total_amount) AS daily_sales
                FROM tb_order
                WHERE order_date BETWEEN %s AND %s
                GROUP BY DATE(order_date)
                ORDER BY sale_date
            """, (f'{start_date} 00:00:00', f'{end_date} 23:59:59'))
            daily_sales = cursor.fetchall()

            # 按商品统计销量
            cursor.execute("""
                SELECT p.product_name, SUM(od.purchase_quantity) AS total_quantity
                FROM tb_order_detail od
                LEFT JOIN tb_product p ON od.product_id = p.product_id
                LEFT JOIN tb_order o ON od.order_id = o.order_id
                WHERE o.order_date BETWEEN %s AND %s
                GROUP BY p.product_name
                ORDER BY total_quantity DESC
            """, (f'{start_date} 00:00:00', f'{end_date} 23:59:59'))
            product_sales = cursor.fetchall()
    finally:
        conn.close()

    return render_template('report/sales.html',
                           daily_sales=daily_sales,
                           product_sales=product_sales,
                           start_date=start_date,
                           end_date=end_date)


# 库存报表
@bp.route('/inventory')
def inventory():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            # 库存预警商品
            cursor.execute("""
                SELECT p.product_name, i.inventory_quantity, i.inventory_threshold
                FROM tb_inventory i
                LEFT JOIN tb_product p ON i.product_id = p.product_id
                WHERE i.inventory_quantity <= i.inventory_threshold
            """)
            warning_inventory = cursor.fetchall()

            # 所有商品库存统计
            cursor.execute("""
                SELECT p.product_name, p.brand, i.inventory_quantity, i.inventory_threshold
                FROM tb_inventory i
                LEFT JOIN tb_product p ON i.product_id = p.product_id
                ORDER BY i.inventory_quantity ASC
            """)
            all_inventory = cursor.fetchall()
    finally:
        conn.close()

    return render_template('report/inventory.html',
                           warning_inventory=warning_inventory,
                           all_inventory=all_inventory)