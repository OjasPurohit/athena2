@echo off
cd /d "%~dp0"
python -c "import ml.anomaly_detector" >nul 2>&1
if errorlevel 1 (
 python -m pip install -r requirements.txt
 if errorlevel 1 goto fail
)
pushd dashboard
if not exist node_modules\vite (
 call npm.cmd ci
 if errorlevel 1 goto fail
)
call npm.cmd run build
if errorlevel 1 goto fail
popd
python paired.py
:fail
pause
