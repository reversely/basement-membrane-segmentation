@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONPATH=%CD%\src"
set "PYTHONUTF8=1"
if /i "%~1"=="microscopy" (
    uv run --project microscopy --locked --no-dev python -m microscopy %*
    goto done
)
set "extras=--extra encoder"
uv run --locked --python 3.13 %extras% python -m nomad_harness.launch %*
:done
set "result=%ERRORLEVEL%"
popd
exit /b %result%
