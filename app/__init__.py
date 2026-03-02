from flask import Flask, redirect, url_for
from flask_session import Session
from app.config import Config

# 导入所有蓝图（直接导入，避免中转）
from app.routes.auth import bp as auth_bp
from app.routes.user import bp as user_bp
from app.routes.customer import bp as customer_bp
from app.routes.product import bp as product_bp
from app.routes.order import bp as order_bp
from app.routes.inventory import bp as inventory_bp
from app.routes.report import bp as report_bp

def create_app():
    """创建Flask应用实例"""
    app = Flask(__name__)
    app.config.from_object(Config)
    Session(app)  # 初始化Session

    # 注册蓝图（名称唯一，URL前缀区分）
    app.register_blueprint(auth_bp)  # 登录/首页无前缀
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(customer_bp, url_prefix='/customer')
    app.register_blueprint(product_bp, url_prefix='/product')
    app.register_blueprint(order_bp, url_prefix='/order')
    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    app.register_blueprint(report_bp, url_prefix='/report')

    # 首页重定向到登录页
    @app.route('/')
    def index_redirect():
        return redirect(url_for('auth.login'))

    return app