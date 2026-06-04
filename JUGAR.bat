@echo off
cd /d "%~dp0"

echo Verificando Python...
py -3 --version
if errorlevel 1 (
    echo ERROR: Python no encontrado. Instala Python 3 desde python.org
    pause
    exit
)

echo Verificando pygame...
py -3 -c "import pygame" >nul 2>&1
if errorlevel 1 (
    echo Instalando pygame...
    py -3 -m pip install pygame
)

echo Iniciando ARTC WAS BASHED...
py -3 main.py

pause
