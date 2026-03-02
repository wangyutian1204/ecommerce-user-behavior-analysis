from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from app.db import get_db_connection

# 蓝图名称唯一：inventory
bp = Blueprint('inventory', __name__)


# 库存列表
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
                SELECT i.*, p.product_name, p.brand
                FROM tb_inventory i
                LEFT JOIN tb_product p ON i.product_id = p.product_id
                ORDER BY i.inventory_id DESC
            """)
            inventories = cursor.fetchall()
    finally:
        conn.close()

    return render_template('inventory/list.html', inventories=inventories)


# 添加库存
@bp.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        # 获取商品列表
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tb_product")
            products = cursor.fetchall()

        if request.method == 'POST':
            product_id = request.form['product_id']
            quantity = request.form['quantity']
            threshold = request.form['threshold']

            # 检查是否已存在该商品库存
            cursor.execute("SELECT * FROM tb_inventory WHERE product_id=%s", (product_id,))
            if cursor.fetchone():
                return render_template('inventory/add.html', products=products, error="该商品已存在库存记录")

            # 插入库存
            sql = """
                INSERT INTO tb_inventory 
                (product_id, inventory_quantity, inventory_threshold)
                VALUES (%s, %s, %s)
            """
            cursor.execute(sql, (product_id, quantity, threshold))
            conn.commit()
            return redirect(url_for('inventory.list'))
    finally:
        conn.close()

    return render_template('inventory/add.html', products=products)


# 编辑库存
@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        # 获取商品列表
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tb_product")
            products = cursor.fetchall()

            if request.method == 'POST':
                # 更新库存信息
                product_id = request.form['product_id']
                quantity = request.form['quantity']
                threshold = request.form['threshold']

                sql = """
                    UPDATE tb_inventory 
                    SET product_id=%s, inventory_quantity=%s, inventory_threshold=%s
                    WHERE inventory_id=%s
                """
                cursor.execute(sql, (product_id, quantity, threshold, id))
                conn.commit()
                return redirect(url_for('inventory.list'))
            else:
                # 查询库存信息
                cursor.execute("SELECT * FROM tb_inventory WHERE inventory_id=%s", (id,))
                inventory = cursor.fetchone()
                return render_template('inventory/edit.html', inventory=inventory, products=products)
    finally:
        conn.close()


# 删除库存
@bp.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tb_inventory WHERE inventory_id=%s", (id,))
            conn.commit()
    finally:
        conn.close()

    return redirect(url_for('inventory.list'))