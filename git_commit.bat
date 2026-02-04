@echo off
chcp 65001 >nul
cd /d "%~dp0"

git init 2>nul
git add index.html README.md excel_converter.py requirements.txt .gitignore start_server.bat
git add -u
git status

git commit -m "feat: 엑셀 온라인안분 변환기 - 시트 선택, 표 인식, FREE 999 처리, 팀 공용 배포" 2>nul
if %errorlevel% equ 0 (
    echo.
    echo 커밋 완료.
) else (
    echo.
    echo Git이 설치되어 있지 않거나 커밋할 변경 사항이 없을 수 있습니다.
    echo Git 설치: https://git-scm.com/download/win
    pause
)
