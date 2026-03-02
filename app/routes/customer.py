from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from app.db import get_db_connection

# 蓝图名称唯一：customer
bp = Blueprint('customer', __name__)


# 客户列表
@bp.route('/list')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tb_customer ORDER BY customer_id DESC")
            customers = cursor.fetchall()
    finally:
        conn.close()

    return render_template('customer/list.html', customers=customers)


# 添加客户
@bp.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        name = request.form['name']
        gender = request.form['gender']
        phone = request.form['phone']
        address = request.form['address']
        customer_type = request.form['customer_type']

        conn = get_db_connection()
        if not conn:
            return "数据库连接失败"

        try:
            with conn.cursor() as cursor:
                sql = """
                    INSERT INTO tb_customer 
                    (customer_name, gender, phone, address, customer_type, register_time)
                    VALUES (%s, %s, %s, %s, %s, NOW())
                """
                cursor.execute(sql, (name, gender, phone, address, customer_type))
                conn.commit()
                return redirect(url_for('customer.list'))
        finally:
            conn.close()

    return render_template('customer/add.html')


# 编辑客户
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
                # 更新客户信息
                name = request.form['name']
                gender = request.form['gender']
                phone = request.form['phone']
                address = request.form['address']
                customer_type = request.form['customer_type']

                sql = """
                    UPDATE tb_customer 
                    SET customer_name=%s, gender=%s, phone=%s, address=%s, customer_type=%s
                    WHERE customer_id=%s
                """
                cursor.execute(sql, (name, gender, phone, address, customer_type, id))
                conn.commit()
                return redirect(url_for('customer.list'))
            else:
                # 查询客户信息
                cursor.execute("SELECT * FROM tb_customer WHERE customer_id=%s", (id,))
                customer = cursor.fetchone()
                return render_template('customer/edit.html', customer=customer)
    finally:
        conn.close()


# 删除客户
@bp.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tb_customer WHERE customer_id=%s", (id,))
            conn.commit()
    finally:
        conn.close()

    return redirect(url_for('customer.list'))