# -*- coding: utf-8 -*-
"""
DeepSeek API服务 - 有温度的口语化回复
"""
import requests
import json
import sys
import os
import time
import random
import re

current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from backend.config import Config


class DeepSeekService:

    @staticmethod
    def _call_api(messages, max_tokens=600, is_report=False):
        """核心API调用，含重试"""
        max_retries = 3
        timeout = (10, 40 if is_report else 25)

        for attempt in range(max_retries):
            try:
                resp = requests.post(
                    Config.DEEPSEEK_API_URL,
                    headers={'Authorization': f'Bearer {Config.DEEPSEEK_API_KEY}',
                             'Content-Type': 'application/json'},
                    json={'model': Config.DEEPSEEK_MODEL, 'messages': messages,
                          'temperature': 0.8, 'max_tokens': max_tokens},
                    timeout=timeout
                )
                if resp.status_code == 200:
                    result = resp.json()
                    if result.get('choices'):
                        return True, result['choices'][0]['message']['content']
                    return False, "响应格式异常"

                if resp.status_code == 429 or resp.status_code >= 500:
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt * random.uniform(0.8, 1.2))
                        continue
                return False, f"API错误({resp.status_code})"

            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return False, "请求超时"
            except Exception as e:
                return False, str(e)[:80]

        return False, "重试失败"

    @staticmethod
    def generate_diagnosis(question_data, user_answer, is_correct):
        """生成答题诊断 - 口语化、有温度"""
        subject = question_data.get('subject_name') or question_data.get('knowledge_name', '这个知识点')

        if is_correct:
            prompt = f"""学生答对了这道题：
题目：{question_data['content']}
学生选了：{user_answer}（正确答案也是 {question_data['correct_answer']}）
涉及知识点：{subject}

请用轻松、像朋友聊天的语气给学生一个简短鼓励（2-3句话）。
要求：
- 肯定他答对了，夸一下他对这个知识点的理解
- 可以顺带提一个小tips或者延伸一下相关知识，让他有收获感
- 语气自然，像在聊天，不要用"1. 2. 3."这种列表格式
- 控制在100字以内"""
        else:
            prompt = f"""学生答错了这道题：
题目：{question_data['content']}
选项：A.{question_data['option_a']} B.{question_data['option_b']} C.{question_data['option_c']} D.{question_data['option_d']}
学生选了：{user_answer}，正确答案是：{question_data['correct_answer']}
涉及知识点：{subject}

请用温和、像老朋友聊天的语气帮学生分析（3-4句话）。
要求：
- 先简单说一下为什么选 {user_answer} 可能是哪里想偏了
- 再解释为什么 {question_data['correct_answer']} 才是对的，说清楚核心区别
- 语气要鼓励，不要让学生觉得被批评，可以用"没关系""下次注意"这类话
- 不要用编号列表，像说话一样自然流畅
- 控制在120字以内"""

        messages = [
            {
                'role': 'system',
                'content': '你是一个亲切随和的学习伙伴，说话自然、有温度，像朋友一样帮学生分析题目。绝对不用死板的编号列表，用聊天的语气说话。'
            },
            {'role': 'user', 'content': prompt}
        ]

        success, result = DeepSeekService._call_api(messages, max_tokens=350)
        if success:
            return DeepSeekService._parse_diagnosis(result)
        return DeepSeekService._fallback_diagnosis(question_data, user_answer, is_correct)

    @staticmethod
    def _parse_diagnosis(text):
        """把回复拆成诊断+建议两部分"""
        text = text.strip()
        # 按句子拆分，最后一句作为建议
        sentences = re.split(r'(?<=[。！？])\s*', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        if len(sentences) >= 3:
            return {
                'diagnosis': ''.join(sentences[:-1]),
                'suggestions': sentences[-1]
            }
        return {'diagnosis': text, 'suggestions': '加油，继续保持学习的劲头！💪'}

    @staticmethod
    def _fallback_diagnosis(question_data, user_answer, is_correct):
        knowledge = question_data.get('knowledge_name', '这个知识点')
        if is_correct:
            return {
                'diagnosis': f'答对啦！你选的 {user_answer} 完全正确，看来你对「{knowledge}」掌握得不错～',
                'suggestions': '继续保持这个状态，可以试试更有难度的题目挑战一下自己！💪'
            }
        return {
            'diagnosis': f'这次选了 {user_answer}，不过正确答案是 {question_data["correct_answer"]}，没关系，「{knowledge}」这块再回去看看就清楚了。',
            'suggestions': f'把「{knowledge}」相关的内容重新过一遍，搞清楚各个选项的区别，下次肯定没问题！加油～'
        }

    @staticmethod
    def generate_study_report(answer_history):
        """生成学习报告 - 温暖鼓励风格"""
        if not answer_history:
            return "还没有答题记录，快去开始学习吧！🚀"

        total = len(answer_history)
        correct = sum(1 for r in answer_history if r['is_correct'])
        accuracy = correct / total * 100 if total else 0

        weak = {}
        for r in answer_history:
            if not r['is_correct']:
                k = r.get('knowledge_name', '未知知识点')
                weak[k] = weak.get(k, 0) + 1

        weak_text = '、'.join(f'{k}({v}次)' for k, v in
                              sorted(weak.items(), key=lambda x: x[1], reverse=True)[:4])

        prompt = f"""学生的学习情况：一共答了{total}题，答对了{correct}题，正确率{accuracy:.1f}%。
需要加强的地方：{weak_text or '暂时没有明显薄弱点'}

请用像朋友聊天的语气，给学生写一段学习总结（150字左右）。
要求：
- 先给个整体评价，根据正确率给出不同风格的反馈（高就鼓励，低就打气）
- 如果有薄弱点，自然地提一下需要注意的地方
- 给2-3条接地气的建议，不要太官方
- 整体语气温暖、真诚，像老朋友在聊天，不要用标题和列表
- 可以适当用emoji让回复更活泼"""

        messages = [
            {
                'role': 'system',
                'content': '你是一个真诚关心学生的学习伙伴，说话有温度、接地气，不说废话，像朋友一样给反馈。'
            },
            {'role': 'user', 'content': prompt}
        ]

        success, result = DeepSeekService._call_api(messages, max_tokens=400, is_report=True)
        if success:
            return result

        # 降级回复也要有温度
        if accuracy >= 80:
            intro = f"哇，正确率 {accuracy:.1f}%，表现相当不错！"
        elif accuracy >= 60:
            intro = f"正确率 {accuracy:.1f}%，还可以，继续努力！"
        else:
            intro = f"正确率 {accuracy:.1f}%，没关系，慢慢来，学习就是这样的。"

        report = f"{intro} 共答了{total}题，答对{correct}题。"
        if weak:
            report += f"\n需要多花点时间在：{'、'.join(list(weak.keys())[:3])}。加油！💪"
        return report