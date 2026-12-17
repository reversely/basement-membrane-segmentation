@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONPATH=%CD%\src"
set "PYTHONUTF8=1"
set "extras=--extra encoder"
uv run --locked --python 3.13 %extras% python -m nomad_harness.launch %*
set "result=%ERRORLEVEL%"
popd
exit /b %result%
