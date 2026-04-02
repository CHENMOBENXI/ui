# AI学习诊断系统 - 使用说明

## 项目简介
基于DeepSeek API的个性化试题认知诊断与反馈系统。通过AI分析学生答题情况，提供智能化的学习诊断和个性化建议。

## 技术栈
- **后端**: Python + Flask
- **前端**: HTML + CSS + JavaScript
- **数据库**: MySQL
- **AI**: DeepSeek API

## 快速开始

### 第一步：安装Python依赖

打开命令提示符（CMD），进入backend目录：

```bash
cd D:\aixuexi\backend
pip install -r requirements.txt
```

### 第二步：初始化数据库

1. 打开MySQL命令行或MySQL Workbench
2. 执行database.sql文件中的所有SQL语句

**方法1：使用MySQL命令行**
```bash
mysql -u root -p < database.sql
# 输入密码: 123456
```

**方法2：使用MySQL Workbench**
- 打开MySQL Workbench
- 连接到本地MySQL服务器
- 打开database.sql文件
- 点击执行（闪电图标）

### 第三步：启动后端服务

在backend目录下运行：

```bash
python app.py
```

看到以下信息表示启动成功：
```
==================================================
AI学习诊断系统启动中...
访问地址: http://localhost:5000
==================================================
```

### 第四步：访问系统

打开浏览器，访问：
```
http://localhost:5000
```

## 测试账号

系统已预置两个测试账号：

1. **学生账号**
   - 用户名: student
   - 密码: 123456

2. **测试账号**
   - 用户名: test
   - 密码: test

您也可以自己注册新账号。

## 主要功能

### 1. 用户认证
- 用户注册（用户名至少3个字符，密码至少6个字符）
- 用户登录
- 会话管理

### 2. 在线答题
- 随机抽取10道C++题目
- 单选题作答
- 实时提交答案

### 3. AI智能诊断（核心功能）
- 答题后自动调用DeepSeek API
- 分析学生答题思路
- 指出知识点误区
- 提供详细讲解
- 给出学习建议

### 4. 答题历史
- 查看所有答题记录
- 显示正确/错误状态
- 关联知识点标签
- 记录答题时间

### 5. 学习报告
- AI生成个性化学习报告
- 分析整体学习情况
- 识别薄弱知识点
- 提供学习路径建议

### 6. 统计数据
- 总答题数
- 正确题数
- 正确率

## 项目结构

```
D:\aixuexi\
├── backend\                  # 后端代码
│   ├── app.py               # Flask主应用
│   ├── config.py            # 配置文件
│   ├── models.py            # 数据库模型
│   ├── database.sql         # 数据库初始化脚本
│   ├── requirements.txt     # Python依赖
│   ├── routes\              # 路由模块
│   │   ├── auth.py         # 认证路由
│   │   ├── questions.py    # 题目路由
│   │   └── diagnosis.py    # 诊断路由
│   └── services\            # 服务模块
│       └── deepseek_service.py  # DeepSeek API服务
├── frontend\                 # 前端代码
│   ├── index.html           # 登录页
│   ├── dashboard.html       # 主页
│   ├── exam.html            # 答题页
│   └── css\
│       └── style.css        # 样式文件
└── README.md                # 说明文档
```

## 数据库表结构

### users - 用户表
- id: 用户ID
- username: 用户名
- password: 密码（SHA256加密）
- email: 邮箱
- created_at: 创建时间

### knowledge_points - 知识点表
- id: 知识点ID
- name: 知识点名称
- description: 描述
- category: 分类

### questions - 题目表
- id: 题目ID
- content: 题干
- option_a/b/c/d: 选项
- correct_answer: 正确答案
- knowledge_id: 关联知识点
- difficulty: 难度

### answer_records - 答题记录表
- id: 记录ID
- user_id: 用户ID
- question_id: 题目ID
- user_answer: 用户答案
- is_correct: 是否正确
- answered_at: 答题时间

### diagnosis_records - 诊断记录表
- id: 诊断ID
- answer_record_id: 答题记录ID
- diagnosis_text: 诊断内容
- suggestions: 学习建议
- created_at: 创建时间

## DeepSeek API配置

系统已配置好DeepSeek API：
- API Key: sk-98c728bf43274d63b96cfe4d319da040
- 模型: deepseek-chat
- 温度: 0.7

如需修改，请编辑`backend/config.py`文件。

## 常见问题

### Q1: 启动时提示"ModuleNotFoundError"
**A**: 确保已安装所有依赖：
```bash
pip install -r requirements.txt
```

### Q2: 无法连接数据库
**A**: 检查MySQL服务是否启动，密码是否为123456

### Q3: API调用失败
**A**: 检查网络连接，确认DeepSeek API Key有效

### Q4: 页面无法访问
**A**: 确保Flask后端已启动，端口5000未被占用

### Q5: 前端请求跨域错误
**A**: 后端已配置CORS，如仍有问题请检查浏览器控制台

## 系统截图

### 登录页面
- 用户登录/注册界面
- 表单验证
- 测试账号提示

### 主页仪表盘
- 统计卡片（总题数、正确数、正确率）
- 功能入口（开始答题、答题历史、学习报告）

### 答题页面
- 题目显示
- 选项选择
- 进度提示
- 难度标签

### 结果反馈
- 对错显示
- 答案对比
- AI诊断分析（重点）
- 学习建议

### 学习报告
- AI生成的个性化报告
- 薄弱知识点分析
- 学习路径建议

## 开发说明

### 添加新题目
编辑`database.sql`，在INSERT语句中添加新题目数据。

### 修改DeepSeek提示词
编辑`backend/services/deepseek_service.py`中的`_build_prompt`方法。

### 调整前端样式
编辑`frontend/css/style.css`文件。

### 扩展功能
在相应的路由文件中添加新的API端点。

## 注意事项

1. **安全性**: 生产环境请修改SECRET_KEY和数据库密码
2. **API限制**: DeepSeek API有调用频率限制，注意控制
3. **数据备份**: 定期备份MySQL数据库
4. **日志记录**: 后端已输出错误日志到控制台

## 技术支持

如遇问题，请检查：
1. Python版本（建议3.8+）
2. MySQL版本（建议5.7+）
3. 网络连接
4. API Key有效性

## 版本信息
- 版本: 1.0.0
- 日期: 2024年12月
- 作者: 毕业设计项目

## 祝您答辩顺利！🎓
