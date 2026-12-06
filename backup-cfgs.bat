@echo off
rem Backup das CFGs do CyberShoke, rodando no seu PC (o site bloqueia o GitHub Actions).
rem Requisitos: Python e Git instalados. Rode dentro da pasta do repositorio.
cd /d "%~dp0"
git pull --rebase origin main
python -m pip install --quiet requests
python scripts\backup_cybershoke_cfg.py --max 1100
git add backup/cybershoke-cfg
git diff --cached --quiet && (echo Sem mudancas & goto fim)
git commit -m "Backup das CFGs do CyberShoke"
git push origin HEAD:main
:fim
pause
