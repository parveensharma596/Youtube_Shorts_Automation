@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "D:\RamayanaShorts"

python batch_generate_characters.py
if errorlevel 1 goto :err

echo Batch completed successfully.
pause
exit /b 0

:err
echo Script exited with an error.
pause
exit /b 1