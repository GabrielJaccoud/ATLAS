@echo off
setlocal
cd /d "%~dp0.." || goto erro
if not exist "atlas\worlds\nexus_local.py" (
  echo A pasta completa do NEXUS nao foi encontrada.
  echo Baixe o branch atlas-consciousness-nexus-v0.1 do repositorio ATLAS.
  goto erro
)
echo Verificando Python 3.12 ou superior...
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,12) else 1)" >nul 2>&1
  if not errorlevel 1 goto usar_py
)
where python >nul 2>&1
if not errorlevel 1 (
  python -c "import sys; sys.exit(0 if sys.version_info >= (3,12) else 1)" >nul 2>&1
  if not errorlevel 1 goto usar_python
)
echo Python 3.12 ou superior nao encontrado. Instale Python antes de continuar.
goto erro

:usar_py
py -3 -m atlas.worlds.nexus_local --db nexus-meta.sqlite3 --health
goto resultado

:usar_python
python -m atlas.worlds.nexus_local --db nexus-meta.sqlite3 --health

:resultado
set "RESULTADO=%errorlevel%"
echo.
if "%RESULTADO%"=="0" (
  echo Diagnostico concluido. Servicos e modelo local disponiveis.
) else (
  echo Diagnostico ainda nao pronto. Copie as mensagens acima para analise.
)
echo Nenhuma indexacao, instalacao ou abertura de portas foi solicitada.
pause
exit /b %RESULTADO%

:erro
pause
exit /b 1
