@echo off
REM Build do Orion Backend com Nuitka (Windows)
@echo off
setlocal enabledelayedexpansion

echo ==========================================
echo Building Orion Backend with Nuitka
echo ==========================================

set BACKEND_DIR=%CD%
set DIST_DIR=%CD%\..\dist\sidecar

if not exist "%DIST_DIR%" mkdir "%DIST_DIR%"

REM Verifica Nuitka
where nuitka >nul 2>&1 || (
    echo Instalando Nuitka...
    pip install nuitka ordered-set
)

echo Limpando builds anteriores...
if exist "build" rmdir /s /q build
if exist "*.dist" rmdir /s /q *.dist
if exist "*.build" rmdir /s /q *.build
if exist "%CD%\..\dist\sidecar\orion-backend.exe" del "%CD%\..\dist\sidecar\orion-backend.exe"

echo Copiando arquivos necessarios...
REM Copia estrutura src se existir
if exist "src" xcopy /E /I /Y src "..\dist\sidecar\src\"

echo Compilando com Nuitka...
nuitka ^
    --standalone ^
    --assume-yes-for-downloads ^
    --follow-imports ^
    --include-package=fastapi ^
    --include-package=uvicorn ^
    --include-package=faster_whisper ^
    --include-package=httpx ^
    --include-package=pydantic ^
    --include-package=sqlalchemy ^
    --include-package=chromadb ^
    --include-package=sentence_transformers ^
    --include-package=httpx ^
    --include-package=pydantic_settings ^
    --include-package=python_dotenv ^
    --include-package=aiosqlite ^
    --include-package=chromadb ^
    --include-package=sentence_transformers ^
    --include-package=httpx ^
    --include-package=torch ^
    --include-package=torchaudio ^
    --include-package=transformers ^
    --include-package=huggingface_hub ^
    --include-package=tokenizers ^
    --include-package=onnxruntime ^
    --include-package=piper_tts ^
    --include-package=edge_tts ^
    --include-package=websockets ^
    --include-package=asyncio ^
    --include-package=json ^
    --include-package=logging ^
    --include-package=threading ^
    --include-package=pathlib ^
    --include-package=tempfile ^
    --include-package=subprocess ^
    --include-package=signal ^
    --include-package=os ^
    --include-package=sys ^
    --include-package=json ^
    --include-package=time ^
    --include-package=datetime ^
    --include-package=uuid ^
    --include-package=hashlib ^
    --include-package=base64 ^
    --include-package=mimetypes ^
    --include-package=email ^
    --include-package=urllib ^
    --include-package=html ^
    --include-package=re ^
    --include-package=collections ^
    --include-package=dataclasses ^
    --include-package=typing ^
    --include-package=enum ^
    --include-package=itertools ^
    --include-package=functools ^
    --include-package=contextlib ^
    --include-package=asyncio ^
    --include-package=inspect ^
    --include-package=importlib ^
    --include-package=pkgutil ^
    --include-package=importlib_metadata ^
    --include-package=packaging ^
    --include-package=certifi ^
    --include-package=charset_normalizer ^
    --include-package=idna ^
    --include-package=urllib3 ^
    --include-package=sniffio ^
    --include-package=anyio ^
    --include-package=exceptiongroup ^
    --include-package=click ^
    --include-package=colorama ^
    --include-package=tqdm ^
    --include-package=requests ^
    --include-package=filelock ^
    --include-package=regex ^
    --include-package=sacremoses ^
    --include-package=protobuf ^
    --include-package=absl_py ^
    --include-package=tensorboard ^
    --include-package=google_auth_oauthlib ^
    --include-package=google_auth ^
    --include-package=oauthlib ^
    --include-package=rsa ^
    --include-package=pyasn1 ^
    --include-package=pyasn1_modules ^
    --include-package=cachetools ^
    --include-package=googleapis_common_protos ^
    --include-package=grpcio ^
    --include-package=protobuf ^
    --enable-plugin=multiprocessing ^
    --lto=yes ^
    --jobs=4 ^
    --output-dir=..\dist\sidecar ^
    --output-filename=orion-backend ^
    REM --windows-icon-from-ico=..\icons\icon.ico ^
    --company-name="Orion AI" ^
    --product-name="Orion Backend" ^
    --file-version=1.0.0.0 ^
    --product-version=1.0.0.0 ^
    --copyright="2024 Orion AI" ^
    --windows-uac-admin ^
    --windows-console-mode=disable ^
    main.py

echo.
echo ==========================================
echo Build concluido com sucesso!
echo Binario: ..\dist\sidecar\orion-backend.exe
echo ==========================================

if exist "..\dist\sidecar\orion-backend.exe" (
    for %%F in ("..\dist\sidecar\orion-backend.exe") do echo Tamanho: %%~zF bytes
) else (
    echo ERRO: Binario nao encontrado!
    exit /b 1
)