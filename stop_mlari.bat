@echo off
echo Deteniendo MLARI Core y el laboratorio simulado...
taskkill /FI "WINDOWTITLE eq MLARI Core*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq MLARI Lab*" /F >nul 2>&1
echo Hecho. (XAMPP/Apache/MariaDB no se tocan; detenlos desde el Panel de Control de XAMPP.)
