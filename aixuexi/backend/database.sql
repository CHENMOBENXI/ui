-- AI学习诊断系统数据库初始化脚本
-- 创建数据库
CREATE DATABASE IF NOT EXISTS ai_diagnosis_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ai_diagnosis_system;

-- 1. 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码（哈希后）',
    email VARCHAR(100) COMMENT '邮箱',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 2. 知识点表
CREATE TABLE IF NOT EXISTS knowledge_points (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL COMMENT '知识点名称',
    description TEXT COMMENT '知识点描述',
    category VARCHAR(50) COMMENT '分类（如：基础语法、指针、类等）',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='知识点表';

-- 3. 题目表
CREATE TABLE IF NOT EXISTS questions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    content TEXT NOT NULL COMMENT '题干',
    option_a VARCHAR(500) COMMENT '选项A',
    option_b VARCHAR(500) COMMENT '选项B',
    option_c VARCHAR(500) COMMENT '选项C',
    option_d VARCHAR(500) COMMENT '选项D',
    correct_answer CHAR(1) NOT NULL COMMENT '正确答案（A/B/C/D）',
    knowledge_id INT COMMENT '关联知识点ID',
    difficulty ENUM('简单', '中等', '困难') DEFAULT '中等' COMMENT '难度',
    explanation TEXT COMMENT '题目解析',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (knowledge_id) REFERENCES knowledge_points(id),
    INDEX idx_knowledge (knowledge_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='题目表';

-- 4. 答题记录表
CREATE TABLE IF NOT EXISTS answer_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '用户ID',
    question_id INT NOT NULL COMMENT '题目ID',
    user_answer CHAR(1) NOT NULL COMMENT '用户答案',
    is_correct BOOLEAN NOT NULL COMMENT '是否正确',
    answered_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '答题时间',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (question_id) REFERENCES questions(id),
    INDEX idx_user_time (user_id, answered_at),
    INDEX idx_question (question_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='答题记录表';

-- 5. 诊断记录表
CREATE TABLE IF NOT EXISTS diagnosis_records (
    id INT PRIMARY KEY AUTO_INCREMENT,
    answer_record_id INT NOT NULL COMMENT '答题记录ID',
    diagnosis_text TEXT COMMENT 'AI诊断内容',
    suggestions TEXT COMMENT '学习建议',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (answer_record_id) REFERENCES answer_records(id),
    INDEX idx_answer_record (answer_record_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='诊断记录表';

-- 插入知识点数据
INSERT INTO knowledge_points (name, description, category) VALUES
('变量与数据类型', '理解C++基本数据类型、变量声明和初始化', '基础语法'),
('运算符', '掌握算术、关系、逻辑运算符及其优先级', '基础语法'),
('控制结构', '理解if-else、switch、循环语句的使用', '基础语法'),
('函数', '掌握函数定义、调用、参数传递和返回值', '函数'),
('数组', '理解一维、多维数组的声明和使用', '数组与指针'),
('指针', '掌握指针的概念、声明和基本操作', '数组与指针'),
('引用', '理解引用的概念及与指针的区别', '数组与指针'),
('类与对象', '掌握面向对象编程基础概念', '面向对象'),
('构造函数', '理解构造函数的作用和使用方法', '面向对象'),
('继承与多态', '掌握继承、虚函数和多态性', '面向对象');

-- 插入C++示例题目
INSERT INTO questions (content, option_a, option_b, option_c, option_d, correct_answer, knowledge_id, difficulty) VALUES

('在C++中，下列哪个是正确的整型变量声明？', 
'int x = 10;', 'integer x = 10;', 'Int x = 10;', 'INTEGER x = 10;', 
'A', 1, '简单'),

('以下哪个不是C++的基本数据类型？', 
'int', 'float', 'string', 'char', 
'C', 1, '简单'),

('表达式 5 + 3 * 2 的结果是多少？', 
'16', '11', '13', '10', 
'B', 2, '简单'),

('在C++中，逻辑与运算符是哪个？', 
'&', '&&', 'AND', 'and', 
'B', 2, '简单'),

('以下哪个if语句的语法是正确的？', 
'if x > 5 then', 'if (x > 5)', 'if x > 5:', 'if [x > 5]', 
'B', 3, '简单'),

('for循环的执行顺序是：', 
'初始化 -> 条件判断 -> 循环体 -> 更新', '条件判断 -> 初始化 -> 循环体 -> 更新', 
'循环体 -> 条件判断 -> 更新 -> 初始化', '初始化 -> 循环体 -> 条件判断 -> 更新', 
'A', 3, '中等'),

('函数的返回类型void表示：', 
'返回空指针', '返回0', '没有返回值', '返回空字符串', 
'C', 4, '简单'),

('以下哪种函数参数传递方式可以修改原始变量的值？', 
'值传递', '引用传递', '常量传递', '以上都不能', 
'B', 4, '中等'),

('声明一个包含10个整数的数组，正确的语法是：', 
'int arr[10];', 'int arr(10);', 'array<int, 10> arr;', 'int[10] arr;', 
'A', 5, '简单'),

('数组下标从哪个数字开始？', 
'1', '0', '-1', '任意数字', 
'B', 5, '简单'),

('指针变量存储的是：', 
'一个整数值', '另一个变量的地址', '一个字符', '一个浮点数', 
'B', 6, '简单'),

('获取变量x的地址，应该使用：', 
'*x', '&x', 'x&', 'address(x)', 
'B', 6, '简单'),

('引用与指针的主要区别是：', 
'引用可以为空，指针不能', '引用必须初始化，指针可以不初始化', 
'引用可以重新赋值，指针不能', '没有区别', 
'B', 7, '中等'),

('类的成员默认访问权限是：', 
'public', 'private', 'protected', '没有限制', 
'B', 8, '中等'),

('构造函数的名称必须：', 
'以create开头', '与类名相同', '以init开头', '任意名称', 
'B', 9, '简单'),

('析构函数的作用是：', 
'创建对象', '初始化对象', '销毁对象时释放资源', '复制对象', 
'C', 9, '中等'),

('实现多态性需要使用：', 
'静态函数', '友元函数', '虚函数', '内联函数', 
'C', 10, '困难'),

('下列代码的输出是什么？\nint x = 5;\nint y = ++x;\ncout << y;', 
'5', '6', '7', '编译错误', 
'B', 2, '中等'),

('delete运算符的作用是：', 
'删除变量', '释放动态分配的内存', '删除文件', '清空数组', 
'B', 6, '中等'),

('纯虚函数的声明方式是：', 
'virtual void func();', 'virtual void func() = 0;', 
'pure virtual void func();', 'abstract void func();', 
'B', 10, '困难');

-- 创建测试用户
INSERT INTO users (username, password, email) VALUES
('student', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 'student@test.com'),
('test', '9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08', 'test@test.com');

-- 说明：
-- 测试用户1: username=student, password=123456
-- 测试用户2: username=test, password=test
