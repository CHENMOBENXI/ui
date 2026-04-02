# -*- coding: utf-8 -*-
"""
配置文件 - 存储所有系统配置信息
"""

class Config:
    """系统配置类"""
    
    # Flask配置
    SECRET_KEY = 'your-secret-key-change-in-production'
    
    # 数据库配置
    MYSQL_HOST = 'localhost'
    MYSQL_PORT = 5201
    MYSQL_USER = 'root'
    MYSQL_PASSWORD = 'asde'  # 你的MySQL密码
    MYSQL_DATABASE = 'ai_diagnosis_system'
    
    # DeepSeek API配置
    DEEPSEEK_API_KEY = 'sk-98c728bf43274d63b96cfe4d319da040'
    DEEPSEEK_API_URL = 'https://api.deepseek.com/v1/chat/completions'
    DEEPSEEK_MODEL = 'deepseek-chat'
    
    # 应用配置
    DEBUG = True
    PORT = 5000
    HOST = '0.0.0.0'
