# -*- coding: utf-8 -*-
"""Flask application entrypoint."""
import os
import sys

from flask import Flask, request, send_from_directory
from flask_cors import CORS

current_file = os.path.abspath(__file__)
backend_dir = os.path.dirname(current_file)
project_root = os.path.dirname(backend_dir)
sys.path.insert(0, project_root)

from backend.config import Config

legacy_frontend_dir = os.path.join(project_root, 'frontend')
vue_dist_dir = os.path.join(project_root, 'frontend-vue', 'dist')
frontend_dir = vue_dist_dir if os.path.isdir(vue_dist_dir) else legacy_frontend_dir
using_vue_dist = frontend_dir == vue_dist_dir

app = Flask(__name__, static_folder=frontend_dir, static_url_path='')
app.config['SECRET_KEY'] = Config.SECRET_KEY
app.config['JSON_AS_ASCII'] = False

CORS(app, supports_credentials=True)

from backend.routes.auth import auth_bp
from backend.routes.questions import questions_bp
from backend.routes.diagnosis import diagnosis_bp
from backend.routes.admin import admin_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(questions_bp, url_prefix='/api/questions')
app.register_blueprint(diagnosis_bp, url_prefix='/api/diagnosis')
app.register_blueprint(admin_bp, url_prefix='/api/admin')


def serve_spa():
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/')
def index():
    return serve_spa()


@app.route('/legacy-admin')
def legacy_admin():
    return send_from_directory(legacy_frontend_dir, 'admin/index.html')


@app.route('/dashboard')
@app.route('/exam')
@app.route('/wrong')
def spa_routes():
    if using_vue_dist:
        return serve_spa()

    legacy_pages = {
        '/manage-ax2024': os.path.join('admin', 'index.html'),
        '/dashboard': 'dashboard.html',
        '/exam': 'exam.html',
        '/wrong': 'wrong.html'
    }
    return send_from_directory(legacy_frontend_dir, legacy_pages[request.path])


@app.route('/manage-ax2024')
def admin_entry():
    return legacy_admin()


@app.route('/legacy-assets/<path:path>')
def legacy_assets(path):
    return send_from_directory(os.path.join(legacy_frontend_dir, 'assets'), path)


@app.route('/legacy-css/<path:path>')
def legacy_css(path):
    return send_from_directory(os.path.join(legacy_frontend_dir, 'css'), path)


@app.route('/<path:path>')
def static_files(path):
    if using_vue_dist:
        requested_file = os.path.join(app.static_folder, path)
        if os.path.isfile(requested_file):
            return send_from_directory(app.static_folder, path)
        return serve_spa()
    return send_from_directory(app.static_folder, path)


@app.errorhandler(404)
def not_found(error):
    return {'success': False, 'message': '资源不存在'}, 404


@app.errorhandler(500)
def server_error(error):
    return {'success': False, 'message': '服务器错误'}, 500


if __name__ == '__main__':
    print('=' * 50)
    print('AI 学习诊断系统启动中...')
    print(f'用户端: http://localhost:{Config.PORT}')
    print(f'管理端: http://localhost:{Config.PORT}/manage-ax2024')
    print(f'旧版后台: http://localhost:{Config.PORT}/legacy-admin')
    print('=' * 50)
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
