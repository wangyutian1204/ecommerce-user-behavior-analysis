from flask import Blueprint, render_template, request, redirect, url_for, session
import pymysql
from app.db import get_db_connection

# 蓝图名称唯一：user
bp = Blueprint('user', __name__)


# 用户列表
@bp.route('/list')
def list():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM tb_user ORDER BY user_id DESC")
            users = cursor.fetchall()
    finally:
        conn.close()

    return render_template('user/list.html', users=users)


# 添加用户
@bp.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        conn = get_db_connection()
        if not conn:
            return "数据库连接失败"

        try:
            with conn.cursor() as cursor:
                # 检查用户名是否重复
                cursor.execute("SELECT * FROM tb_user WHERE user_name=%s", (username,))
                if cursor.fetchone():
                    return render_template('user/add.html', error="用户名已存在")

                # 插入用户（密码MD5加密）
                sql = "INSERT INTO tb_user (user_name, password, role) VALUES (%s, MD5(%s), %s)"
                cursor.execute(sql, (username, password, role))
                conn.commit()
                return redirect(url_for('user.list'))
        finally:
            conn.close()

    return render_template('user/add.html')


# 编辑用户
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
                # 更新用户信息
                username = request.form['username']
                role = request.form['role']
                password = request.form.get('password', '')

                sql = "UPDATE tb_user SET user_name=%s, role=%s"
                params = [username, role]

                # 密码不为空时更新
                if password:
                    sql += ", password=MD5(%s)"
                    params.append(password)

                sql += " WHERE user_id=%s"
                params.append(id)

                cursor.execute(sql, params)
                conn.commit()
                return redirect(url_for('user.list'))
            else:
                # 查询用户信息
                cursor.execute("SELECT * FROM tb_user WHERE user_id=%s", (id,))
                user = cursor.fetchone()
                return render_template('user/edit.html', user=user)
    finally:
        conn.close()


# 删除用户
@bp.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    conn = get_db_connection()
    if not conn:
        return "数据库连接失败"

    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tb_user WHERE user_id=%s", (id,))
            conn.commit()
    finally:
        conn.close()

    return redirect(url_for('user.list'))