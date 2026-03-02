from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from app.db import get_db_connection

# 蓝图名称唯一：order
bp = Blueprint('order', __name__)


# 订单列表
@bp.route('/list')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT o.*, c.customer_name 
                FROM tb_order o
                LEFT JOIN tb_customer c ON o.customer_id = c.customer_id
                ORDER BY o.order_id DESC
            """)
            orders = cursor.fetchall()
    finally:
        conn.close()

    return render_template('order/list.html', orders=orders)


# 添加订单
@bp.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        # 获取客户和商品列表（用于下拉选择）
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tb_customer")
            customers = cursor.fetchall()

            cursor.execute("SELECT * FROM tb_product")
            products = cursor.fetchall()

        if request.method == 'POST':
            customer_id = request.form['customer_id']
            product_id = request.form['product_id']
            quantity = request.form['quantity']
            order_status = request.form['order_status']

            # 获取商品单价
            cursor.execute("SELECT unit_price FROM tb_product WHERE product_id=%s", (product_id,))
            unit_price = cursor.fetchone()['unit_price']
            total_amount = float(unit_price) * int(quantity)

            # 插入订单
            sql = """
                INSERT INTO tb_order 
                (customer_id, product_id, purchase_quantity, total_amount, order_status, order_date)
                VALUES (%s, %s, %s, %s, %s, NOW())
            """
            cursor.execute(sql, (customer_id, product_id, quantity, total_amount, order_status))
            conn.commit()

            # 更新库存（扣减）
            cursor.execute("""
                UPDATE tb_inventory 
                SET inventory_quantity = inventory_quantity - %s
                WHERE product_id=%s
            """, (quantity, product_id))
            conn.commit()

            return redirect(url_for('order.list'))
    finally:
        conn.close()

    return render_template('order/add.html', customers=customers, products=products)


# 编辑订单
@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            # 获取客户和商品列表
            cursor.execute("SELECT * FROM tb_customer")
            customers = cursor.fetchall()

            cursor.execute("SELECT * FROM tb_product")
            products = cursor.fetchall()

            if request.method == 'POST':
                # 更新订单信息
                customer_id = request.form['customer_id']
                product_id = request.form['product_id']
                quantity = request.form['quantity']
                order_status = request.form['order_status']

                # 获取原订单数量（用于恢复库存）
                cursor.execute("SELECT purchase_quantity, product_id FROM tb_order WHERE order_id=%s", (id,))
                old_order = cursor.fetchone()
                old_quantity = old_order['purchase_quantity']
                old_product_id = old_order['product_id']

                # 恢复原商品库存
                cursor.execute("""
                    UPDATE tb_inventory 
                    SET inventory_quantity = inventory_quantity + %s
                    WHERE product_id=%s
                """, (old_quantity, old_product_id))

                # 获取新商品单价
                cursor.execute("SELECT unit_price FROM tb_product WHERE product_id=%s", (product_id,))
                unit_price = cursor.fetchone()['unit_price']
                total_amount = float(unit_price) * int(quantity)

                # 更新订单
                sql = """
                    UPDATE tb_order 
                    SET customer_id=%s, product_id=%s, purchase_quantity=%s, total_amount=%s, order_status=%s
                    WHERE order_id=%s
                """
                cursor.execute(sql, (customer_id, product_id, quantity, total_amount, order_status, id))

                # 扣减新商品库存
                cursor.execute("""
                    UPDATE tb_inventory 
                    SET inventory_quantity = inventory_quantity - %s
                    WHERE product_id=%s
                """, (quantity, product_id))

                conn.commit()
                return redirect(url_for('order.list'))
            else:
                # 查询订单信息
                cursor.execute("SELECT * FROM tb_order WHERE order_id=%s", (id,))
                order = cursor.fetchone()
                return render_template('order/edit.html', order=order, customers=customers, products=products)
    finally:
        conn.close()


# 删除订单
@bp.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            # 获取订单信息（用于恢复库存）
            cursor.execute("SELECT purchase_quantity, product_id FROM tb_order WHERE order_id=%s", (id,))
            order = cursor.fetchone()

            # 恢复库存
            cursor.execute("""
                UPDATE tb_inventory 
                SET inventory_quantity = inventory_quantity + %s
                WHERE product_id=%s
            """, (order['purchase_quantity'], order['product_id']))

            # 删除订单
            cursor.execute("DELETE FROM tb_order WHERE order_id=%s", (id,))
            conn.commit()
    finally:
        conn.close()

    return redirect(url_for('order.list'))