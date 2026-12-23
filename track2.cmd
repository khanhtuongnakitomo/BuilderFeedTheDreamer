@echo off
setlocal
set "VIRTUAL_ENV=%~dp0.venv\win"
set "PATH=%VIRTUAL_ENV%\Scripts;%PATH%"
rem Prevent packages in the virtual environment from using the project's Git history as their own version.
if not defined GIT_CEILING_DIRECTORIES set "GIT_CEILING_DIRECTORIES=%VIRTUAL_ENV%"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "HARBOR_TELEMETRY=0"
set "LITELLM_LOCAL_MODEL_COST_MAP=True"
if not exist "%VIRTUAL_ENV%\Scripts\track2.exe" (
    echo Run setup.cmd first to install Track 2. 1>&2
    exit /b 1
)
if not exist "%~dp0kit\track2.json" (
    echo Missing VNPT kit. Run setup.cmd first. 1>&2
    exit /b 1
)
pushd "%~dp0kit" || exit /b 1
if /i "%~1"=="v1" (
    if not "%~2"=="" (
        echo Use run --help for custom options. 1>&2
        popd
        exit /b 2
    )
    if not exist ".env.team" (
        echo Add api-keys.json and rerun setup.cmd before using V1. 1>&2
        popd
        exit /b 1
    )
    goto checkdocker
)
if /i "%~2"=="--help" goto launch
if /i "%~2"=="-h" goto launch
if /i "%~3"=="--help" goto launch
if /i "%~3"=="-h" goto launch
if /i "%~1"=="doctor" goto checkdocker
if /i "%~1"=="run" goto checkdocker
if /i "%~1"=="batch" goto checkdocker
goto launch
:checkdocker
docker version --format "{{.Server.Version}}" >nul 2>&1 && goto launch
docker desktop start --timeout 120
if errorlevel 1 (
    echo Could not start Docker Desktop. Check its status and retry. 1>&2
    popd
    exit /b 1
)
:launch
if /i "%~1"=="v1" (
    "%VIRTUAL_ENV%\Scripts\track2.exe" run -p tasks/examples/d4.tong-tien-hoa-don.s0008 --agent-import-path team.agent:V1Agent -n 1
) else if "%~1"=="" (
    echo Shortcut: track2.cmd v1 runs one D4 example using V Pro.
    "%VIRTUAL_ENV%\Scripts\track2.exe" --help
) else (
    "%VIRTUAL_ENV%\Scripts\track2.exe" %*
)
set "status=%ERRORLEVEL%"
popd
exit /b %status%
