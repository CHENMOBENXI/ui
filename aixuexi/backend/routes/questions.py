# -*- coding: utf-8 -*-
"""题目路由 - 含类目筛选、错题回顾、学情分析"""
from flask import Blueprint, request, jsonify, session
from backend.models import Question, Answer, Category, Subject, Grade
from backend.services.deepseek_service import DeepSeekService

questions_bp = Blueprint('questions', __name__)


def require_login(f):
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': '请先登录'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper


@questions_bp.route('/categories', methods=['GET'])
@require_login
def get_categories():
    categories = Category.get_all()
    subjects = Subject.get_all()
    grades = Grade.get_all()
    return jsonify({'success': True, 'categories': categories,
                    'subjects': subjects, 'grades': grades})


@questions_bp.route('/random', methods=['GET'])
@require_login
def get_random_questions():
    # 错题专练模式：直接按 id 列表取题
    ids_param = request.args.get('ids')
    if ids_param:
        try:
            ids = [int(i) for i in ids_param.split(',') if i.strip()]
            questions = Question.get_by_ids(ids)
            return jsonify({'success': True, 'questions': questions})
        except Exception as e:
            return jsonify({'success': False, 'message': '获取错题失败'}), 500

    limit = request.args.get('limit', 10, type=int)
    category_id = request.args.get('category_id', type=int)
    subject_id = request.args.get('subject_id', type=int)
    grade_id = request.args.get('grade_id', type=int)
    difficulty = request.args.get('difficulty')

    try:
        questions = Question.get_random(limit, category_id, subject_id, grade_id, difficulty)
        return jsonify({'success': True, 'questions': questions})
    except Exception as e:
        return jsonify({'success': False, 'message': '获取题目失败'}), 500


@questions_bp.route('/submit', methods=['POST'])
@require_login
def submit_answer():
    try:
        data = request.get_json()
        question_id = data.get('question_id')
        user_answer = data.get('answer', '').strip().upper()

        if not question_id or not user_answer:
            return jsonify({'success': False, 'message': '参数错误'}), 400

        question = Question.get_by_id(question_id)
        if not question:
            return jsonify({'success': False, 'message': '题目不存在'}), 404

        is_correct = (user_answer == question['correct_answer'])
        user_id = session['user_id']
        answer_record_id = Answer.create(user_id, question_id, user_answer, is_correct)

        # 答对时删除错题记录，不触发 AI
        if is_correct:
            Answer.delete_wrong_by_question(user_id, question_id)
            return jsonify({
                'success': True,
                'is_correct': True,
                'correct_answer': question['correct_answer'],
                'explanation': question.get('explanation', ''),
                'diagnosis': None,
                'suggestions': None,
                'answer_record_id': answer_record_id
            })

        # 答错才触发 AI 诊断
        diagnosis_result = DeepSeekService.generate_diagnosis(question, user_answer, is_correct)

        from backend.models import Diagnosis
        Diagnosis.create(answer_record_id, diagnosis_result['diagnosis'], diagnosis_result['suggestions'])

        return jsonify({
            'success': True,
            'is_correct': False,
            'correct_answer': question['correct_answer'],
            'explanation': question.get('explanation', ''),
            'diagnosis': diagnosis_result['diagnosis'],
            'suggestions': diagnosis_result['suggestions'],
            'answer_record_id': answer_record_id
        })
    except Exception as e:
        import traceback; traceback.print_exc()
        return jsonify({'success': False, 'message': '提交失败，请重试'}), 500

@questions_bp.route('/history', methods=['GET'])
@require_login
def get_history():
    user_id = session['user_id']
    limit = request.args.get('limit', 50, type=int)
    history = Answer.get_user_history(user_id, limit)
    return jsonify({'success': True, 'history': history})


@questions_bp.route('/wrong', methods=['GET'])
@require_login
def get_wrong_answers():
    user_id = session['user_id']
    limit = request.args.get('limit', 50, type=int)
    wrong = Answer.get_wrong_answers(user_id, limit)
    return jsonify({'success': True, 'wrong_answers': wrong, 'total': len(wrong)})


@questions_bp.route('/statistics', methods=['GET'])
@require_login
def get_statistics():
    user_id = session['user_id']
    stats = Answer.get_statistics(user_id)
    if stats['total_questions']:
        stats['accuracy'] = round(stats['correct_count'] / stats['total_questions'] * 100, 2)
    else:
        stats['accuracy'] = 0
    return jsonify({'success': True, 'statistics': stats})


@questions_bp.route('/analysis', methods=['GET'])
@require_login
def get_analysis():
    user_id = session['user_id']
    try:
        knowledge_stats = Answer.get_knowledge_stats(user_id)
        daily_stats = Answer.get_daily_stats(user_id, days=14)
        category_stats = Answer.get_category_stats(user_id)
        difficulty_stats = Answer.get_difficulty_stats(user_id)

        return jsonify({
            'success': True,
            'knowledge_stats': knowledge_stats,
            'daily_stats': [dict(r, date=str(r['date'])) for r in daily_stats],
            'category_stats': category_stats,
            'difficulty_stats': difficulty_stats
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500