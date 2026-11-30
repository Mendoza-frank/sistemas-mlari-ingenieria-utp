@echo off
setlocal
cd /d "%~dp0"
echo Iniciando MLARI Core (FastAPI)...
start "MLARI Core" mlari-core\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --app-dir mlari-core
echo Iniciando laboratorio simulado (SNMP + SSH)...
start "MLARI Lab" mlari-core\.venv\Scripts\python.exe lab\start_lab.py
echo.
echo MLARI Core:   http://127.0.0.1:8000/docs
echo Cacti/MLARI:  http://localhost/cacti/plugins/mlari/index.php
echo (Apache y MariaDB de XAMPP deben estar iniciados por separado.)
endlocal
