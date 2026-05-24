@echo off
set "PASTA=%~dp0"

echo Iniciando backend Python...
start "Backend API" cmd /k "cd /d "%PASTA%" && python api.py"

timeout /t 2 /nobreak > nul

echo Iniciando Flutter...
start "Flutter Dashboard" cmd /k "cd /d "%PASTA%dashboard_ata" && flutter run -d chrome --web-port 8081"

echo.
echo Tudo iniciado! Aguarde o Chrome abrir...