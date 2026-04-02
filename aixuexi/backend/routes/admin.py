# -*- coding: utf-8 -*-
"""
管理员路由 - 通过 /secret-admin-panel 访问
"""
from flask import Blueprint, request, jsonify, session
from backend.models import Admin, Subject, Grade, Category, KnowledgePoint, Question, Answer, User

admin_bp = Blueprint('admin', __name__)

ADMIN_SESSION_KEY = 'admin_id'


def require_admin(f):
    def wrapper(*args, **kwargs):
        if ADMIN_SESSION_KEY not in session:
            return jsonify({'success': False, 'message': '请先登录管理员账号'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper


# ─── 管理员认证 ──────────────────────────────────────────────────────────────

@admin_bp.route('/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'success': False, 'message': '请输入账号密码'}), 400

    import hashlib
    hashed = hashlib.sha256(password.encode()).hexdigest()
    admin = Admin.find_by_username(username)

    if not admin or admin['password'] != hashed:
        return jsonify({'success': False, 'message': '账号或密码错误'}), 401

    session[ADMIN_SESSION_KEY] = admin['id']
    session['admin_username'] = admin['username']
    return jsonify({'success': True, 'username': admin['username']})


@admin_bp.route('/logout', methods=['POST'])
def admin_logout():
    session.pop(ADMIN_SESSION_KEY, None)
    session.pop('admin_username', None)
    return jsonify({'success': True})


@admin_bp.route('/check', methods=['GET'])
def admin_check():
    if ADMIN_SESSION_KEY in session:
        return jsonify({'logged_in': True, 'username': session.get('admin_username')})
    return jsonify({'logged_in': False})


# ─── 总览统计 ────────────────────────────────────────────────────────────────

@admin_bp.route('/overview', methods=['GET'])
@require_admin
def get_overview():
    try:
        from backend.models import Database
        q_count = Database.execute_query("SELECT COUNT(*) as cnt FROM questions", fetch_one=True)
        u_count = Database.execute_query("SELECT COUNT(*) as cnt FROM users", fetch_one=True)
        a_stats = Answer.get_all_stats()
        cat_count = Database.execute_query("SELECT COUNT(*) as cnt FROM categories", fetch_one=True)

        return jsonify({
            'success': True,
            'overview': {
                'total_questions': q_count['cnt'] if q_count else 0,
                'total_users': u_count['cnt'] if u_count else 0,
                'total_answers': a_stats['total_answers'] if a_stats else 0,
                'correct_answers': a_stats['correct_answers'] if a_stats else 0,
                'active_users': a_stats['active_users'] if a_stats else 0,
                'total_categories': cat_count['cnt'] if cat_count else 0,
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 学科管理 ────────────────────────────────────────────────────────────────

@admin_bp.route('/subjects', methods=['GET'])
@require_admin
def get_subjects():
    return jsonify({'success': True, 'subjects': Subject.get_all()})


@admin_bp.route('/subjects', methods=['POST'])
@require_admin
def create_subject():
    data = request.get_json()
    try:
        sid = Subject.create(data['name'], data.get('icon', '📚'), data.get('sort_order', 0))
        return jsonify({'success': True, 'id': sid})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/subjects/<int:sid>', methods=['PUT'])
@require_admin
def update_subject(sid):
    data = request.get_json()
    try:
        Subject.update(sid, data['name'], data.get('icon', '📚'), data.get('sort_order', 0))
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/subjects/<int:sid>', methods=['DELETE'])
@require_admin
def delete_subject(sid):
    try:
        Subject.delete(sid)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 年级管理 ────────────────────────────────────────────────────────────────

@admin_bp.route('/grades', methods=['GET'])
@require_admin
def get_grades():
    return jsonify({'success': True, 'grades': Grade.get_all()})


@admin_bp.route('/grades', methods=['POST'])
@require_admin
def create_grade():
    data = request.get_json()
    try:
        gid = Grade.create(data['name'], data.get('sort_order', 0))
        return jsonify({'success': True, 'id': gid})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/grades/<int:gid>', methods=['PUT'])
@require_admin
def update_grade(gid):
    data = request.get_json()
    try:
        Grade.update(gid, data['name'], data.get('sort_order', 0))
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/grades/<int:gid>', methods=['DELETE'])
@require_admin
def delete_grade(gid):
    try:
        Grade.delete(gid)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 类目管理 ────────────────────────────────────────────────────────────────

@admin_bp.route('/categories', methods=['GET'])
@require_admin
def get_categories():
    return jsonify({'success': True, 'categories': Category.get_all()})


@admin_bp.route('/categories', methods=['POST'])
@require_admin
def create_category():
    data = request.get_json()
    try:
        cid = Category.create(
            data['name'],
            data.get('subject_id'),
            data.get('grade_id'),
            data.get('description', ''),
            data.get('sort_order', 0)
        )
        return jsonify({'success': True, 'id': cid})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/categories/<int:cid>', methods=['PUT'])
@require_admin
def update_category(cid):
    data = request.get_json()
    try:
        Category.update(cid, data['name'], data.get('subject_id'),
                        data.get('grade_id'), data.get('description', ''), data.get('sort_order', 0))
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/categories/<int:cid>', methods=['DELETE'])
@require_admin
def delete_category(cid):
    try:
        Category.delete(cid)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 知识点管理 ──────────────────────────────────────────────────────────────

@admin_bp.route('/knowledge', methods=['GET'])
@require_admin
def get_knowledge():
    return jsonify({'success': True, 'knowledge_points': KnowledgePoint.get_all()})


@admin_bp.route('/knowledge', methods=['POST'])
@require_admin
def create_knowledge():
    data = request.get_json()
    try:
        kid = KnowledgePoint.create(
            data['name'], data.get('description', ''), data.get('category', ''),
            data.get('subject_id'), data.get('grade_id')
        )
        return jsonify({'success': True, 'id': kid})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/knowledge/<int:kid>', methods=['PUT'])
@require_admin
def update_knowledge(kid):
    data = request.get_json()
    try:
        KnowledgePoint.update(kid, data['name'], data.get('description', ''), data.get('category', ''), data.get('subject_id'))
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/knowledge/<int:kid>', methods=['DELETE'])
@require_admin
def delete_knowledge(kid):
    try:
        from backend.models import Database
        # 先把引用该知识点的题目的knowledge_id置NULL，再删除
        refs = Database.execute_query(
            "SELECT COUNT(*) as cnt FROM questions WHERE knowledge_id = %s", (kid,), fetch_one=True
        )
        ref_count = refs['cnt'] if refs else 0
        if ref_count > 0:
            Database.execute_update(
                "UPDATE questions SET knowledge_id = NULL WHERE knowledge_id = %s", (kid,)
            )
        KnowledgePoint.delete(kid)
        return jsonify({
            'success': True,
            'message': f'知识点已删除' + (f'，{ref_count} 道题目的知识点已自动清除' if ref_count > 0 else '')
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 题目管理 ────────────────────────────────────────────────────────────────

@admin_bp.route('/questions', methods=['GET'])
@require_admin
def get_questions():
    category_id = request.args.get('category_id', type=int)
    subject_id = request.args.get('subject_id', type=int)
    difficulty = request.args.get('difficulty')
    questions = Question.get_all(category_id=category_id, subject_id=subject_id, difficulty=difficulty)
    return jsonify({'success': True, 'questions': questions, 'total': len(questions)})


@admin_bp.route('/questions', methods=['POST'])
@require_admin
def create_question():
    data = request.get_json()
    try:
        qid = Question.create(
            data['content'], data['option_a'], data['option_b'],
            data['option_c'], data['option_d'], data['correct_answer'].upper(),
            data.get('knowledge_id'), data.get('difficulty', '中等'),
            data.get('explanation', ''),
            data.get('category_id'), data.get('subject_id'), data.get('grade_id')
        )
        return jsonify({'success': True, 'id': qid})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/questions/<int:qid>', methods=['PUT'])
@require_admin
def update_question(qid):
    data = request.get_json()
    try:
        Question.update(
            qid, data['content'], data['option_a'], data['option_b'],
            data['option_c'], data['option_d'], data['correct_answer'].upper(),
            data.get('knowledge_id'), data.get('difficulty', '中等'),
            data.get('explanation', ''),
            data.get('category_id'), data.get('subject_id'), data.get('grade_id')
        )
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@admin_bp.route('/questions/<int:qid>', methods=['DELETE'])
@require_admin
def delete_question(qid):
    try:
        from backend.models import Database
        # 查询有多少答题记录引用该题
        refs = Database.execute_query(
            "SELECT COUNT(*) as cnt FROM answer_records WHERE question_id = %s",
            (qid,), fetch_one=True
        )
        ref_count = refs['cnt'] if refs else 0

        # 先删除相关的诊断记录，再删答题记录，最后删题目
        if ref_count > 0:
            Database.execute_update(
                "DELETE FROM diagnosis_records WHERE answer_record_id IN "
                "(SELECT id FROM answer_records WHERE question_id = %s)", (qid,)
            )
            Database.execute_update(
                "DELETE FROM answer_records WHERE question_id = %s", (qid,)
            )

        Question.delete(qid)
        return jsonify({
            'success': True,
            'message': f'题目已删除' + (f'，同时清除了 {ref_count} 条相关答题记录' if ref_count > 0 else '')
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 用户管理 ────────────────────────────────────────────────────────────────

@admin_bp.route('/users', methods=['GET'])
@require_admin
def get_users():
    try:
        users = User.get_all()
        return jsonify({'success': True, 'users': users})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 用户学情详情 ─────────────────────────────────────────────────────────────

@admin_bp.route('/users/<int:uid>/stats', methods=['GET'])
@require_admin
def get_user_stats(uid):
    """获取单个用户的详细学情"""
    try:
        from backend.models import User, Answer
        user = User.find_by_id(uid)
        if not user:
            return jsonify({'success': False, 'message': '用户不存在'}), 404

        stats = Answer.get_statistics(uid)
        knowledge_stats = Answer.get_knowledge_stats(uid)
        category_stats = Answer.get_category_stats(uid)
        daily_stats = Answer.get_daily_stats(uid, days=14)
        wrong = Answer.get_wrong_answers(uid, limit=10)

        if stats['total_questions'] and stats['total_questions'] > 0:
            stats['accuracy'] = round((stats['correct_count'] or 0) / stats['total_questions'] * 100, 1)
        else:
            stats['accuracy'] = 0

        return jsonify({
            'success': True,
            'user': {'id': user['id'], 'username': user['username'], 'email': user['email']},
            'stats': stats,
            'knowledge_stats': knowledge_stats,
            'category_stats': category_stats,
            'daily_stats': [dict(r, date=str(r['date'])) for r in daily_stats],
            'recent_wrong': wrong
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# ─── 批量导入题目 ─────────────────────────────────────────────────────────────

@admin_bp.route('/questions/import', methods=['POST'])
@require_admin
def import_questions():
    """批量导入题目（JSON格式）"""
    try:
        data = request.get_json()
        questions_data = data.get('questions', [])
        if not questions_data:
            return jsonify({'success': False, 'message': '没有题目数据'}), 400

        success_count = 0
        error_list = []

        for i, q in enumerate(questions_data):
            try:
                # 必填字段校验
                required = ['content', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_answer']
                missing = [f for f in required if not q.get(f)]
                if missing:
                    error_list.append(f"第{i+1}题缺少字段: {', '.join(missing)}")
                    continue

                correct = q['correct_answer'].strip().upper()
                if correct not in ['A', 'B', 'C', 'D']:
                    error_list.append(f"第{i+1}题正确答案必须是A/B/C/D")
                    continue

                Question.create(
                    q['content'], q['option_a'], q['option_b'], q['option_c'], q['option_d'],
                    correct,
                    q.get('knowledge_id'), q.get('difficulty', '中等'), q.get('explanation', ''),
                    q.get('category_id'), q.get('subject_id'), q.get('grade_id')
                )
                success_count += 1
            except Exception as e:
                error_list.append(f"第{i+1}题导入失败: {str(e)[:50]}")

        return jsonify({
            'success': True,
            'imported': success_count,
            'failed': len(error_list),
            'errors': error_list
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500