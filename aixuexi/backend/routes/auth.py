# -*- coding: utf-8 -*-
"""
认证路由 - 处理用户登录和注册
"""

from flask import Blueprint, request, jsonify, session
from backend.models import User
import hashlib

auth_bp = Blueprint('auth', __name__)


def hash_password(password):
    """密码哈希"""
    return hashlib.sha256(password.encode()).hexdigest()


@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        email = data.get('email', '').strip()

        # 验证输入
        if not username or not password:
            return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

        if len(username) < 3:
            return jsonify({'success': False, 'message': '用户名至少3个字符'}), 400

        if len(password) < 6:
            return jsonify({'success': False, 'message': '密码至少6个字符'}), 400

        # 检查用户名是否已存在
        existing_user = User.find_by_username(username)
        if existing_user:
            return jsonify({'success': False, 'message': '用户名已存在'}), 400

        # 创建用户
        hashed_password = hash_password(password)
        user_id = User.create(username, hashed_password, email)

        return jsonify({
            'success': True,
            'message': '注册成功',
            'user_id': user_id
        })

    except Exception as e:
        print(f"注册错误: {str(e)}")
        return jsonify({'success': False, 'message': '注册失败，请重试'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()

        # 验证输入
        if not username or not password:
            return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

        # 查找用户
        user = User.find_by_username(username)
        if not user:
            return jsonify({'success': False, 'message': '用户名或密码错误'}), 401

        # 验证密码
        hashed_password = hash_password(password)
        if user['password'] != hashed_password:
            return jsonify({'success': False, 'message': '用户名或密码错误'}), 401

        # 设置session
        session['user_id'] = user['id']
        session['username'] = user['username']

        return jsonify({
            'success': True,
            'message': '登录成功',
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user.get('email', '')
            }
        })

    except Exception as e:
        print(f"登录错误: {str(e)}")
        return jsonify({'success': False, 'message': '登录失败，请重试'}), 500


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """用户登出"""
    session.clear()
    return jsonify({'success': True, 'message': '已退出登录'})


@auth_bp.route('/check', methods=['GET'])
def check_login():
    """检查登录状态"""
    if 'user_id' in session:
        return jsonify({
            'logged_in': True,
            'user': {
                'id': session['user_id'],
                'username': session['username']
            }
        })
    else:
        return jsonify({'logged_in': False})


@auth_bp.route('/change_password', methods=['POST'])
def change_password():
    """修改密码"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    data = request.get_json()
    old_password = data.get('old_password', '')
    new_password = data.get('new_password', '')

    if not old_password or not new_password:
        return jsonify({'success': False, 'message': '请填写完整信息'}), 400
    if len(new_password) < 6:
        return jsonify({'success': False, 'message': '新密码至少6位'}), 400

    import hashlib
    old_hashed = hashlib.sha256(old_password.encode()).hexdigest()
    new_hashed = hashlib.sha256(new_password.encode()).hexdigest()

    from backend.models import User, Database
    user = User.find_by_id(session['user_id'])
    if not user or user['password'] != old_hashed:
        return jsonify({'success': False, 'message': '原密码错误'}), 400

    Database.execute_update(
        "UPDATE users SET password = %s WHERE id = %s",
        (new_hashed, session['user_id'])
    )
    return jsonify({'success': True, 'message': '密码修改成功'})