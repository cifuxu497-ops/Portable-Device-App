@echo off
rem 切换到批处理文件所在目录
cd "%~dp0"
rem 切换到后端服务目录
cd "strip软件\strip2"
rem 启动后端服务
python app.py
pause