#!/bin/bash
# Build script for Orion Backend using Nuitka
# Uso: ./build_nuitka.sh

set -e

echo "=========================================="
echo "Building Orion Backend with Nuitka"
echo "=========================================="

# Diretórios
BACKEND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DIST_DIR="$BACKEND_DIR/../dist/sidecar"
SCRIPTS_DIR="$BACKEND_DIR/scripts"

# Cria diretórios
mkdir -p "$DIST_DIR"
mkdir -p "$SCRIPTS_DIR"

# Verifica se Nuitka está instalado
if ! command -v nuitka &> /dev/null; then
    echo "Instalando Nuitka..."
    pip install nuitka ordered-set
fi

echo "Limpando builds anteriores..."
rm -rf "$DIST_DIR/orion-backend"*
rm -rf "$BACKEND_DIR/build"
rm -rf "$BACKEND_DIR/*.dist"
rm -rf "$BACKEND_DIR/*.build"

echo "Copiando arquivos necessários..."
# Copia arquivos de configuração necessários
cp -r "$BACKEND_DIR/src" "$DIST_DIR/" 2>/dev/null || true
cp "$BACKEND_DIR/requirements.txt" "$DIST_DIR/" 2>/dev/null || true

echo "Compilando com Nuitka..."
cd "$BACKEND_DIR"

nuitka \
    --standalone \
    --assume-yes-for-downloads \
    --follow-imports \
    --include-package=fastapi \
    --include-package=uvicorn \
    --include-package=faster_whisper \
    --include-package=httpx \
    --include-package=pydantic \
    --include-package=sqlalchemy \
    --include-package=chromadb \
    --include-package=sentence_transformers \
    --include-package=httpx \
    --include-package=pydantic_settings \
    --include-package=python_dotenv \
    --include-package=aiosqlite \
    --include-package=chromadb \
    --include-package=sentence_transformers \
    --include-package=httpx \
    --include-package=torch \
    --include-package=torchaudio \
    --include-package=transformers \
    --include-package=huggingface_hub \
    --include-package=tokenizers \
    --include-package=onnxruntime \
    --include-package=piper_tts \
    --include-package=edge_tts \
    --include-package=websockets \
    --include-package=asyncio \
    --include-package=json \
    --include-package=logging \
    --include-package=threading \
    --include-package=pathlib \
    --include-package=tempfile \
    --include-package=subprocess \
    --include-package=signal \
    --include-package=os \
    --include-package=sys \
    --include-package=json \
    --include-package=time \
    --include-package=datetime \
    --include-package=uuid \
    --include-package=hashlib \
    --include-package=base64 \
    --include-package=mimetypes \
    --include-package=email \
    --include-package=urllib \
    --include-package=html \
    --include-package=re \
    --include-package=collections \
    --include-package=dataclasses \
    --include-package=typing \
    --include-package=enum \
    --include-package=itertools \
    --include-package=functools \
    --include-package=contextlib \
    --include-package=asyncio \
    --include-package=inspect \
    --include-package=importlib \
    --include-package=pkgutil \
    --include-package=importlib_metadata \
    --include-package=packaging \
    --include-package=certifi \
    --include-package=charset_normalizer \
    --include-package=idna \
    --include-package=urllib3 \
    --include-package=sniffio \
    --include-package=anyio \
    --include-package=exceptiongroup \
    --include-package=click \
    --include-package=colorama \
    --include-package=tqdm \
    --include-package=requests \
    --include-package=filelock \
    --include-package=regex \
    --include-package=sacremoses \
    --include-package=protobuf \
    --include-package=absl_py \
    --include-package=tensorboard \
    --include-package=google_auth_oauthlib \
    --include-package=google_auth \
    --include-package=oauthlib \
    --include-package=rsa \
    --include-package=pyasn1 \
    --include-package=pyasn1_modules \
    --include-package=cachetools \
    --include-package=googleapis_common_protos \
    --include-package=grpcio \
    --include-package=protobuf \
    --enable-plugin=multiprocessing \
    --enable-plugin=threading \
    --lto=yes \
    --jobs=4 \
    --output-dir=../dist/sidecar \
    --output-filename=orion-backend \
    --windows-icon-from-ico=../icons/icon.ico \
    --company-name="Orion AI" \
    --product-name="Orion Backend" \
    --file-version=1.0.0.0 \
    --product-version=1.0.0.0 \
    --copyright="2024 Orion AI" \
    --windows-uac-admin \
    --windows-console-mode=disable \
    main.py

echo ""
echo "=========================================="
echo "Build concluído com sucesso!"
echo "Binário: ../dist/sidecar/orion-backend.exe"
echo "=========================================="

# Verifica se o binário foi criado
if [ -f "../dist/sidecar/orion-backend.exe" ]; then
    SIZE=$(du -h "../dist/sidecar/orion-backend.exe" | cut -f1)
    echo "Tamanho do binário: $SIZE"
else
    echo "ERRO: Binário não encontrado!"
    exit 1
fi