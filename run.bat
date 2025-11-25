@echo off
echo 正在激活conda环境...
call conda activate economy

if errorlevel 1 (
    echo.
    echo 错误：无法激活conda环境！
    echo 请先创建环境：conda env create -f environment.yml
    echo.
    pause
    exit /b 1
)

echo.
echo 环境激活成功！
echo 正在启动应用...
echo.
echo 请在浏览器中访问：http://localhost:5001
echo 按 Ctrl+C 停止服务器
echo.

python app.py

pause

