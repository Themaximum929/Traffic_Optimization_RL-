@echo off
echo ========================================
echo Preparing Repository for GitHub
echo ========================================

echo.
echo [1/5] Cleaning up temporary files...
if exist edge_model_temp.h5 del edge_model_temp.h5
if exist logs\*.json del /q logs\*.json
if exist logs\*.txt del /q logs\*.txt
for /d /r . %%d in (__pycache__) do @if exist "%%d" rd /s /q "%%d"

echo [2/5] Renaming README for GitHub...
if exist README_GITHUB.md (
    copy /y README_GITHUB.md README.md
    echo README.md updated
)

echo [3/5] Creating essential directories...
if not exist logs mkdir logs
if not exist models mkdir models
echo. > logs\.gitkeep
echo. > models\.gitkeep

echo [4/5] Verifying .gitignore...
if exist .gitignore (
    echo .gitignore found
) else (
    echo WARNING: .gitignore not found!
)

echo [5/5] Repository ready!
echo.
echo ========================================
echo Next Steps:
echo ========================================
echo 1. git init
echo 2. git add .
echo 3. git commit -m "Initial commit"
echo 4. Create repo on GitHub
echo 5. git remote add origin YOUR_REPO_URL
echo 6. git push -u origin main
echo ========================================
echo.
pause
