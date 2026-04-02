# -*- coding: utf-8 -*-
"""
诊断路由 - 处理学习报告和诊断相关功能
"""
from flask import Blueprint, request, jsonify, session
from backend.models import  Answer
from backend.services.deepseek_service import DeepSeekService

diagnosis_bp = Blueprint('diagnosis', __name__)

def require_login(f):
    """登录验证装饰器"""
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': '请先登录'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper


@diagnosis_bp.route('/report', methods=['GET'])
@require_login
def generate_report():
    """生成学习报告"""
    try:
        user_id = session['user_id']
        
        # 获取答题历史
        history = Answer.get_user_history(user_id, limit=100)
        
        if not history:
            return jsonify({
                'success': True,
                'report': '您还没有答题记录，赶快开始学习吧！'
            })
        
        # 调用DeepSeek生成报告
        report = DeepSeekService.generate_study_report(history)
        
        return jsonify({
            'success': True,
            'report': report
        })
        
    except Exception as e:
        print(f"生成报告错误: {str(e)}")
        return jsonify({'success': False, 'message': '生成报告失败'}), 500
