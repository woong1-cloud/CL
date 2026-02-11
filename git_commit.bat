@echo off
chcp 65001 >nul
cd /d "%~dp0"

git init 2>nul
git add index.html README.md excel_converter.py requirements.txt .gitignore start_server.bat git_commit.bat deploy.bat
git add "공유_준비_가이드.md" "팀원_사용_가이드.md"
git add -u
git status

git commit -m "fix: SKU 사이즈 인식 개선 - S/M/L/XL 090~110 정상 출력, FREE 999 처리 분기 수정" 2>nul
if %errorlevel% equ 0 (
    echo.
    echo 커밋 완료.
) else (
    echo.
    echo Git이 설치되어 있지 않거나 커밋할 변경 사항이 없을 수 있습니다.
    echo Git 설치: https://git-scm.com/download/win
    pause
)
