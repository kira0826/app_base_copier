@echo off

setlocal

set PNPMW_DIR=%~dp0

set NODE_EXE=^"^"
set NODE_PATH=%PNPMW_DIR%target\node\
set PNPM_EXE=^"%PNPMW_DIR%target\node\pnpm.cmd^"
set INSTALL_PNPM_COMMAND=^"%PNPMW_DIR%mvnw.cmd^" -Pwebapp frontend:install-node-and-corepack@install-node-and-corepack frontend:corepack@corepack

if not exist %PNPM_EXE% (
  call %INSTALL_PNPM_COMMAND%
)

if exist %NODE_EXE% (
  Rem execute local pnpm with local node, whilst adding local node location to the PATH for this CMD session
  endlocal & echo "%PATH%"|find /i "%NODE_PATH%;">nul || set "PATH=%NODE_PATH%;%PATH%" & call %NODE_EXE% %PNPM_EXE% %*
) else if exist %PNPM_EXE% (
  Rem execute local pnpm, whilst adding local pnpm location to the PATH for this CMD session
  endlocal & echo "%PATH%"|find /i "%NODE_PATH%;">nul || set "PATH=%NODE_PATH%;%PATH%" & call %PNPM_EXE% %*
) else (
  call pnpm %*
)
