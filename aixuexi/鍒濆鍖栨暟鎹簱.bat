@echo off
chcp 65001
cls
echo ================================================
echo 数据库初始化脚本
echo ================================================
echo.
echo 请确保MySQL服务已启动！
echo.
echo 数据库信息:
echo - 主机: localhost
echo - 用户: root
echo - 密码: 123456
echo - 数据库: ai_diagnosis_system
echo.

set /p confirm="确认初始化数据库? (Y/N): "
if /i not "%confirm%"=="Y" (
    echo 已取消
    pause
    exit /b 0
)

echo.
echo 正在执行SQL脚本...
mysql -u root -p123456 < backend\database.sql

if errorlevel 1 (
    echo.
    echo 错误: 数据库初始化失败
    echo 请检查:
    echo 1. MySQL服务是否启动
    echo 2. root密码是否为123456
    echo 3. MySQL命令行工具是否在PATH中
    pause
    exit /b 1
) else (
    echo.
    echo ================================================
    echo 数据库初始化成功！
    echo ================================================
    echo.
    echo 创建的数据库: ai_diagnosis_system
    echo 已插入20道C++题目
    echo 已创建测试账号:
    echo   - student / 123456
    echo   - test / test
    echo.
)

pause
