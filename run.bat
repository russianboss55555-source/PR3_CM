@echo off
setlocal
cd /d "%~dp0"
if /i "%~1"=="test" goto test
if /i "%~1"=="demo" goto demo
echo Usage: run.bat ^<demo^|test^>
exit /b 2

:test
python -m unittest discover -s tests -v
exit /b %errorlevel%

:demo
python -m src.uvm.demo
exit /b %errorlevel%
