@echo off
setlocal
python "%~dp0scripts\install_skills.py"
exit /b %errorlevel%
