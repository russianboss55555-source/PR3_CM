@echo off
setlocal
cd /d "%~dp0"
if /i "%~1"=="test" goto test
echo Usage: run.bat test
exit /b 2

:test
python -m unittest discover -s tests -v
exit /b %errorlevel%
