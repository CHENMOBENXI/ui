# -*- coding: utf-8 -*-
"""
数据库模型 - 封装所有数据库操作（含管理员端和分类支持）
"""
import pymysql
from backend.config import Config
from datetime import datetime


class Database:
    @staticmethod
    def get_connection():
        return pymysql.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

    @staticmethod
    def execute_query(sql, params=None, fetch_one=False):
        conn = Database.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchone() if fetch_one else cursor.fetchall()
        finally:
            conn.close()

    @staticmethod
    def execute_update(sql, params=None):
        conn = Database.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                conn.commit()
                return cursor.lastrowid
        finally:
            conn.close()


class User:
    @staticmethod
    def create(username, password, email=''):
        sql = "INSERT INTO users (username, password, email, created_at) VALUES (%s, %s, %s, %s)"
        return Database.execute_update(sql, (username, password, email, datetime.now()))

    @staticmethod
    def find_by_username(username):
        return Database.execute_query("SELECT * FROM users WHERE username = %s", (username,), fetch_one=True)

    @staticmethod
    def find_by_id(user_id):
        return Database.execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch_one=True)

    @staticmethod
    def get_all():
        return Database.execute_query("SELECT id, username, email, created_at FROM users ORDER BY created_at DESC")


class Admin:
    @staticmethod
    def find_by_username(username):
        return Database.execute_query("SELECT * FROM admins WHERE username = %s", (username,), fetch_one=True)

    @staticmethod
    def find_by_id(admin_id):
        return Database.execute_query("SELECT * FROM admins WHERE id = %s", (admin_id,), fetch_one=True)


class Subject:
    @staticmethod
    def get_all():
        return Database.execute_query("SELECT * FROM subjects ORDER BY sort_order, id")

    @staticmethod
    def create(name, icon='📚', sort_order=0):
        return Database.execute_update(
            "INSERT INTO subjects (name, icon, sort_order) VALUES (%s, %s, %s)", (name, icon, sort_order))

    @staticmethod
    def update(subject_id, name, icon, sort_order):
        return Database.execute_update(
            "UPDATE subjects SET name=%s, icon=%s, sort_order=%s WHERE id=%s", (name, icon, sort_order, subject_id))

    @staticmethod
    def delete(subject_id):
        return Database.execute_update("DELETE FROM subjects WHERE id=%s", (subject_id,))


class Grade:
    @staticmethod
    def get_all():
        return Database.execute_query("SELECT * FROM grades ORDER BY sort_order, id")

    @staticmethod
    def create(name, sort_order=0):
        return Database.execute_update(
            "INSERT INTO grades (name, sort_order) VALUES (%s, %s)", (name, sort_order))

    @staticmethod
    def update(grade_id, name, sort_order):
        return Database.execute_update(
            "UPDATE grades SET name=%s, sort_order=%s WHERE id=%s", (name, sort_order, grade_id))

    @staticmethod
    def delete(grade_id):
        return Database.execute_update("DELETE FROM grades WHERE id=%s", (grade_id,))


class Category:
    @staticmethod
    def get_all():
        sql = """
        SELECT c.*, s.name as subject_name, s.icon as subject_icon, g.name as grade_name
        FROM categories c
        LEFT JOIN subjects s ON c.subject_id = s.id
        LEFT JOIN grades g ON c.grade_id = g.id
        ORDER BY s.sort_order, g.sort_order, c.sort_order, c.id
        """
        return Database.execute_query(sql)

    @staticmethod
    def get_by_id(category_id):
        sql = """
        SELECT c.*, s.name as subject_name, g.name as grade_name
        FROM categories c
        LEFT JOIN subjects s ON c.subject_id = s.id
        LEFT JOIN grades g ON c.grade_id = g.id
        WHERE c.id = %s
        """
        return Database.execute_query(sql, (category_id,), fetch_one=True)

    @staticmethod
    def create(name, subject_id=None, grade_id=None, description='', sort_order=0):
        return Database.execute_update(
            "INSERT INTO categories (name, subject_id, grade_id, description, sort_order) VALUES (%s,%s,%s,%s,%s)",
            (name, subject_id, grade_id, description, sort_order))

    @staticmethod
    def update(category_id, name, subject_id, grade_id, description, sort_order):
        return Database.execute_update(
            "UPDATE categories SET name=%s, subject_id=%s, grade_id=%s, description=%s, sort_order=%s WHERE id=%s",
            (name, subject_id, grade_id, description, sort_order, category_id))

    @staticmethod
    def delete(category_id):
        return Database.execute_update("DELETE FROM categories WHERE id=%s", (category_id,))


class KnowledgePoint:
    @staticmethod
    def get_all():
        return Database.execute_query("SELECT * FROM knowledge_points ORDER BY category, id")

    @staticmethod
    def create(name, description='', category='', subject_id=None, grade_id=None):
        return Database.execute_update(
            "INSERT INTO knowledge_points (name, description, category, subject_id, grade_id) VALUES (%s,%s,%s,%s,%s)",
            (name, description, category, subject_id, grade_id))

    @staticmethod
    def update(kp_id, name, description, category, subject_id=None):
        return Database.execute_update(
            "UPDATE knowledge_points SET name=%s, description=%s, category=%s, subject_id=%s WHERE id=%s",
            (name, description, category, subject_id, kp_id))

    @staticmethod
    def delete(kp_id):
        return Database.execute_update("DELETE FROM knowledge_points WHERE id=%s", (kp_id,))


class Question:
    @staticmethod
    def get_all(category_id=None, subject_id=None, grade_id=None, difficulty=None):
        conditions, params = [], []
        if category_id:
            conditions.append("q.category_id = %s"); params.append(category_id)
        if subject_id:
            conditions.append("q.subject_id = %s"); params.append(subject_id)
        if grade_id:
            conditions.append("q.grade_id = %s"); params.append(grade_id)
        if difficulty:
            conditions.append("q.difficulty = %s"); params.append(difficulty)
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        sql = f"""
        SELECT q.*, k.name as knowledge_name,
               c.name as category_name, s.name as subject_name, g.name as grade_name
        FROM questions q
        LEFT JOIN knowledge_points k ON q.knowledge_id = k.id
        LEFT JOIN categories c ON q.category_id = c.id
        LEFT JOIN subjects s ON q.subject_id = s.id
        LEFT JOIN grades g ON q.grade_id = g.id
        {where} ORDER BY q.id
        """
        return Database.execute_query(sql, params if params else None)

    @staticmethod
    def get_by_id(question_id):
        sql = """
        SELECT q.*, k.name as knowledge_name, k.description as knowledge_desc,
               c.name as category_name, s.name as subject_name, g.name as grade_name
        FROM questions q
        LEFT JOIN knowledge_points k ON q.knowledge_id = k.id
        LEFT JOIN categories c ON q.category_id = c.id
        LEFT JOIN subjects s ON q.subject_id = s.id
        LEFT JOIN grades g ON q.grade_id = g.id
        WHERE q.id = %s
        """
        return Database.execute_query(sql, (question_id,), fetch_one=True)

    @staticmethod
    def get_by_ids(question_ids):
        """按 ID 列表获取题目，用于错题专练"""
        if not question_ids:
            return []
        placeholders = ','.join(['%s'] * len(question_ids))
        sql = f"""
           SELECT q.*, k.name as knowledge_name,
                  c.name as category_name, s.name as subject_name, g.name as grade_name
           FROM questions q
           LEFT JOIN knowledge_points k ON q.knowledge_id = k.id
           LEFT JOIN categories c ON q.category_id = c.id
           LEFT JOIN subjects s ON q.subject_id = s.id
           LEFT JOIN grades g ON q.grade_id = g.id
           WHERE q.id IN ({placeholders})
           ORDER BY RAND()
           """
        return Database.execute_query(sql, question_ids)

    @staticmethod
    def get_random(limit=10, category_id=None, subject_id=None, grade_id=None, difficulty=None):
        conditions, params = [], []
        if category_id:
            conditions.append("q.category_id = %s"); params.append(category_id)
        if subject_id:
            conditions.append("q.subject_id = %s"); params.append(subject_id)
        if grade_id:
            conditions.append("q.grade_id = %s"); params.append(grade_id)
        if difficulty:
            conditions.append("q.difficulty = %s"); params.append(difficulty)
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        sql = f"""
        SELECT q.*, k.name as knowledge_name,
               c.name as category_name, s.name as subject_name, g.name as grade_name
        FROM questions q
        LEFT JOIN knowledge_points k ON q.knowledge_id = k.id
        LEFT JOIN categories c ON q.category_id = c.id
        LEFT JOIN subjects s ON q.subject_id = s.id
        LEFT JOIN grades g ON q.grade_id = g.id
        {where} ORDER BY RAND() LIMIT %s
        """
        params.append(limit)
        return Database.execute_query(sql, params)

    @staticmethod
    def create(content, option_a, option_b, option_c, option_d, correct_answer,
               knowledge_id=None, difficulty='中等', explanation='',
               category_id=None, subject_id=None, grade_id=None):
        sql = """
        INSERT INTO questions
        (content, option_a, option_b, option_c, option_d, correct_answer,
         knowledge_id, difficulty, explanation, category_id, subject_id, grade_id)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """
        return Database.execute_update(sql, (
            content, option_a, option_b, option_c, option_d, correct_answer,
            knowledge_id, difficulty, explanation, category_id, subject_id, grade_id))

    @staticmethod
    def update(question_id, content, option_a, option_b, option_c, option_d,
               correct_answer, knowledge_id, difficulty, explanation,
               category_id, subject_id, grade_id):
        sql = """
        UPDATE questions SET
            content=%s, option_a=%s, option_b=%s, option_c=%s, option_d=%s,
            correct_answer=%s, knowledge_id=%s, difficulty=%s, explanation=%s,
            category_id=%s, subject_id=%s, grade_id=%s
        WHERE id=%s
        """
        return Database.execute_update(sql, (
            content, option_a, option_b, option_c, option_d,
            correct_answer, knowledge_id, difficulty, explanation,
            category_id, subject_id, grade_id, question_id))

    @staticmethod
    def delete(question_id):
        return Database.execute_update("DELETE FROM questions WHERE id=%s", (question_id,))

    @staticmethod
    def get_total_count():
        result = Database.execute_query("SELECT COUNT(*) as cnt FROM questions", fetch_one=True)
        return result['cnt'] if result else 0


class Answer:
    @staticmethod
    def create(user_id, question_id, user_answer, is_correct):
        sql = """
        INSERT INTO answer_records (user_id, question_id, user_answer, is_correct, answered_at)
        VALUES (%s,%s,%s,%s,%s)
        """
        return Database.execute_update(sql, (user_id, question_id, user_answer, is_correct, datetime.now()))

    @staticmethod
    def get_user_history(user_id, limit=50):
        sql = """
        SELECT ar.*, q.content as question_content, q.correct_answer,
               q.option_a, q.option_b, q.option_c, q.option_d, q.explanation,
               k.name as knowledge_name,
               c.name as category_name, s.name as subject_name
        FROM answer_records ar
        JOIN questions q ON ar.question_id = q.id
        LEFT JOIN knowledge_points k ON q.knowledge_id = k.id
        LEFT JOIN categories c ON q.category_id = c.id
        LEFT JOIN subjects s ON q.subject_id = s.id
        WHERE ar.user_id = %s
        ORDER BY ar.answered_at DESC
        LIMIT %s
        """
        return Database.execute_query(sql, (user_id, limit))

    @staticmethod
    def get_wrong_answers(user_id, limit=50):
        sql = """
        SELECT ar.*, q.content as question_content, q.correct_answer,
               q.option_a, q.option_b, q.option_c, q.option_d, q.explanation,
               k.name as knowledge_name,
               c.name as category_name, s.name as subject_name
        FROM answer_records ar
        JOIN questions q ON ar.question_id = q.id
        LEFT JOIN knowledge_points k ON q.knowledge_id = k.id
        LEFT JOIN categories c ON q.category_id = c.id
        LEFT JOIN subjects s ON q.subject_id = s.id
        WHERE ar.user_id = %s AND ar.is_correct = 0
        ORDER BY ar.answered_at DESC
        LIMIT %s
        """
        return Database.execute_query(sql, (user_id, limit))

    @staticmethod
    def get_statistics(user_id):
        sql = """
        SELECT COUNT(*) as total_questions, SUM(is_correct) as correct_count,
               COUNT(DISTINCT question_id) as unique_questions
        FROM answer_records WHERE user_id = %s
        """
        return Database.execute_query(sql, (user_id,), fetch_one=True)

    @staticmethod
    def get_knowledge_stats(user_id):
        sql = """
        SELECT COALESCE(k.name, '未分类') as knowledge_name,
               COALESCE(s.name, '未分类') as subject_name,
               COUNT(*) as total, SUM(ar.is_correct) as correct,
               ROUND(SUM(ar.is_correct)/COUNT(*)*100,1) as accuracy
        FROM answer_records ar
        JOIN questions q ON ar.question_id = q.id
        LEFT JOIN knowledge_points k ON q.knowledge_id = k.id
        LEFT JOIN subjects s ON q.subject_id = s.id
        WHERE ar.user_id = %s
        GROUP BY q.knowledge_id, k.name, q.subject_id, s.name ORDER BY accuracy ASC LIMIT 20
        """
        return Database.execute_query(sql, (user_id,))

    @staticmethod
    def get_daily_stats(user_id, days=14):
        sql = """
        SELECT DATE(answered_at) as date, COUNT(*) as total, SUM(is_correct) as correct
        FROM answer_records
        WHERE user_id = %s AND answered_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
        GROUP BY DATE(answered_at) ORDER BY date ASC
        """
        return Database.execute_query(sql, (user_id, days))

    @staticmethod
    def get_category_stats(user_id):
        sql = """
            SELECT COALESCE(c.name, '未分类') as category_name,
                   COALESCE(s.name, '未分类') as subject_name,
                   COUNT(*) as total, SUM(ar.is_correct) as correct,
                   ROUND(SUM(ar.is_correct)/COUNT(*)*100,1) as accuracy
            FROM answer_records ar
            JOIN questions q ON ar.question_id = q.id
            LEFT JOIN categories c ON q.category_id = c.id
            LEFT JOIN subjects s ON q.subject_id = s.id
            WHERE ar.user_id = %s
            GROUP BY q.category_id, c.name, q.subject_id, s.name ORDER BY total DESC
            """
        return Database.execute_query(sql, (user_id,))

    @staticmethod
    def delete_wrong_by_question(user_id, question_id):
        """答对后删除该题的错误答题记录（先删关联的诊断记录）"""
        conn = Database.get_connection()
        try:
            with conn.cursor() as cursor:
                # 先查出要删的 answer_record id 列表
                cursor.execute(
                    "SELECT id FROM answer_records WHERE user_id=%s AND question_id=%s AND is_correct=0",
                    (user_id, question_id)
                )
                rows = cursor.fetchall()
                if not rows:
                    return
                ids = [r['id'] for r in rows]
                placeholders = ','.join(['%s'] * len(ids))
                # 先删 diagnosis_records 里的关联记录
                cursor.execute(f"DELETE FROM diagnosis_records WHERE answer_record_id IN ({placeholders})", ids)
                # 再删 answer_records
                cursor.execute(f"DELETE FROM answer_records WHERE id IN ({placeholders})", ids)
                conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_difficulty_stats(user_id):
        sql = """
        SELECT q.difficulty, COUNT(*) as total, SUM(ar.is_correct) as correct,
               ROUND(SUM(ar.is_correct)/COUNT(*)*100,1) as accuracy
        FROM answer_records ar
        JOIN questions q ON ar.question_id = q.id
        WHERE ar.user_id = %s GROUP BY q.difficulty
        """
        return Database.execute_query(sql, (user_id,))

    @staticmethod
    def get_all_stats():
        """管理员用：全站统计"""
        sql = """
        SELECT COUNT(*) as total_answers,
               SUM(is_correct) as correct_answers,
               COUNT(DISTINCT user_id) as active_users
        FROM answer_records
        """
        return Database.execute_query(sql, fetch_one=True)


class Diagnosis:
    @staticmethod
    def create(answer_record_id, diagnosis_text, suggestions):
        sql = """
        INSERT INTO diagnosis_records (answer_record_id, diagnosis_text, suggestions, created_at)
        VALUES (%s,%s,%s,%s)
        """
        return Database.execute_update(sql, (answer_record_id, diagnosis_text, suggestions, datetime.now()))

    @staticmethod
    def get_by_answer_id(answer_record_id):
        return Database.execute_query(
            "SELECT * FROM diagnosis_records WHERE answer_record_id = %s",
            (answer_record_id,), fetch_one=True)