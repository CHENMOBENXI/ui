@echo off
chcp 65001
cls
echo ================================================
echo AI学习诊断系统 - 快速启动脚本
echo ================================================
echo.

echo [1/3] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: Python未安装或未添加到PATH
    echo 请先安装Python: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo.

echo [2/3] 检查依赖包...
pip show Flask >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖包...
    cd backend
    pip install -r requirements.txt
    cd ..
) else (
    echo 依赖包已安装
)
echo.

echo [3/3] 启动Flask服务器...
echo.
echo ================================================
echo 系统启动成功！
echo 访问地址: http://localhost:5000
echo 按 Ctrl+C 停止服务器
echo ================================================
echo.

cd backend
python app.py
