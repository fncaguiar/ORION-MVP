#!/usr/bin/env python3
"""Build Orion Backend with Nuitka - Python version for reliable argument parsing"""
import subprocess
import sys
import os
import shutil

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(BACKEND_DIR, "..", "dist", "sidecar")

def main():
    print("==========================================")
    print("Building Orion Backend with Nuitka")
    print("==========================================")

    # Clean previous builds
    dirs_to_clean = [
        os.path.join(BACKEND_DIR, "build"),
        os.path.join(BACKEND_DIR, "dist"),
        os.path.join(BACKEND_DIR, "main.dist"),
        os.path.join(BACKEND_DIR, "main.build"),
    ]
    for d in [os.path.join(BACKEND_DIR, "..", "dist", "sidecar")]:
        if os.path.exists(d):
            shutil.rmtree(d, ignore_errors=True)

    # Create dist directory
    dist_dir = os.path.join(BACKEND_DIR, "..", "dist", "sidecar")
    os.makedirs(d, exist_ok=True)

    # Copy source files
    src_dir = os.path.join(BACKEND_DIR, "..", "dist", "sidecar", "src")
    if os.path.exists(src_dir):
        shutil.rmtree(src_dir, ignore_errors=True)
    shutil.copytree(os.path.join(BACKEND_DIR, "..", "src"), os.path.join(BACKEND_DIR, "..", "dist", "sidecar", "src"))

    # Nuitka command - run from project root
    project_root = os.path.join(BACKEND_DIR, "..")
    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",
        "--assume-yes-for-downloads",
        "--follow-imports",
        "--include-package=fastapi",
        "--include-package=uvicorn",
        "--include-package=faster_whisper",
        "--include-package=httpx",
        "--include-package=pydantic",
        "--include-package=sqlalchemy",
        "--include-package=chromadb",
        "--include-package=sentence_transformers",
        "--include-package=httpx",
        "--include-package=pydantic_settings",
        "--include-package=dotenv",
        "--include-package=aiosqlite",
        "--include-package=chromadb",
        "--include-package=sentence_transformers",
        "--include-package=httpx",
        "--include-package=torch",
        "--include-package=torchaudio",
        "--include-package=transformers",
        "--include-package=huggingface_hub",
        "--include-package=tokenizers",
        "--include-package=onnxruntime",
        "--include-package=piper_tts",
        "--include-package=edge_tts",
        "--include-package=websockets",
        "--include-package=asyncio",
        "--include-package=json",
        "--include-package=logging",
        "--include-package=threading",
        "--include-package=pathlib",
        "--include-package=tempfile",
        "--include-package=subprocess",
        "--include-package=signal",
        "--include-package=os",
        "--include-package=sys",
        "--include-package=json",
        "--include-package=time",
        "--include-package=datetime",
        "--include-package=uuid",
        "--include-package=hashlib",
        "--include-package=base64",
        "--include-package=mimetypes",
        "--include-package=email",
        "--include-package=urllib",
        "--include-package=html",
        "--include-package=re",
        "--include-package=collections",
        "--include-package=dataclasses",
        "--include-package=typing",
        "--include-package=enum",
        "--include-package=itertools",
        "--include-package=functools",
        "--include-package=contextlib",
        "--include-package=asyncio",
        "--include-package=inspect",
        "--include-package=importlib",
        "--include-package=pkgutil",
        "--include-package=importlib_metadata",
        "--include-package=packaging",
        "--include-package=certifi",
        "--include-package=charset_normalizer",
        "--include-package=idna",
        "--include-package=urllib3",
        "--include-package=sniffio",
        "--include-package=anyio",
        "--include-package=exceptiongroup",
        "--include-package=click",
        "--include-package=colorama",
        "--include-package=tqdm",
        "--include-package=requests",
        "--include-package=filelock",
        "--include-package=regex",
        "--include-package=sacremoses",
        "--include-package=protobuf",
        "--include-package=absl_py",
        "--include-package=tensorboard",
        "--include-package=google_auth_oauthlib",
        "--include-package=google_auth",
        "--include-package=oauthlib",
        "--include-package=rsa",
        "--include-package=pyasn1",
        "--include-package=pyasn1_modules",
        "--include-package=cachetools",
        "--include-package=googleapis_common_protos",
        "--include-package=grpcio",
        "--include-package=protobuf",
        "--enable-plugin=multiprocessing",
        "--lto=yes",
        "--jobs=4",
        "--output-dir=../dist/sidecar",
        "--output-filename=orion-backend",
        "--company-name=Orion AI",
        "--product-name=Orion Backend",
        "--file-version=1.0.0.0",
        "--product-version=1.0.0.0",
        "--copyright=2024 Orion AI",
        "--windows-uac-admin",
        "--windows-console-mode=disable",
        "main.py"
    ]
    
    print("Compilando com Nuitka...")
    print("Comando:", " ".join(cmd[:5]) + " ... (truncated)")
    
    try:
        result = subprocess.run(cmd, cwd=project_root, check=True, capture_output=False)
        print("\n==========================================")
        print("Build concluido com sucesso!")
        print("Binario: ../dist/sidecar/orion-backend.exe")
        print("==========================================")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\nERRO: Falha na compilacao (exit code {e.returncode})")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)