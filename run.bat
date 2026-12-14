@echo off
rem Mantiene el bot encendido: si el proceso termina, lo reinicia a los 5 segundos.
:loop
python main.py
echo El bot se detuvo. Reiniciando en 5 segundos (Ctrl+C para salir)...
timeout /t 5 /nobreak >nul
goto loop
