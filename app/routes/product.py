from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from app.db import get_db_connection

# 蓝图名称唯一：product
bp = Blueprint('product', __name__)


# 商品列表
@bp.route('/list')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tb_product ORDER BY product_id DESC")
            products = cursor.fetchall()
    finally:
        conn.close()

    return render_template('product/list.html', products=products)


# 添加商品
@bp.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        name = request.form['name']
        brand = request.form['brand']
        model = request.form['model']
        price = request.form['price']
        specs = request.form['specs']

        conn = get_db_connection()
        if not conn:
            return "数据库连接失败"

        try:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO tb_product 
                    (product_name, brand, model, unit_price, specifications)
                    VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (name, brand, model, price, specs))
                conn.commit()
                return redirect(url_for('product.list'))
        finally:
            conn.close()

    return render_template('product/add.html')


# 编辑商品
@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            if request.method == 'POST':
                # 更新商品信息
                name = request.form['name']
                brand = request.form['brand']
                model = request.form['model']
                price = request.form['price']
                specs = request.form['specs']

                sql = """
                    UPDATE tb_product 
                    SET product_name=%s, brand=%s, model=%s, unit_price=%s, specifications=%s
                    WHERE product_id=%s
                """
                cursor.execute(sql, (name, brand, model, price, specs, id))
                conn.commit()
                return redirect(url_for('product.list'))
            else:
                # 查询商品信息
                cursor.execute("SELECT * FROM tb_product WHERE product_id=%s", (id,))
                product = cursor.fetchone()
                return render_template('product/edit.html', product=product)
    finally:
        conn.close()


# 删除商品
@bp.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tb_product WHERE product_id=%s", (id,))
            conn.commit()
    finally:
        conn.close()

    return redirect(url_for('product.list'))