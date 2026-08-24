import urllib.request
import os

# Voice files to download
voices = [
    ("pt_BR-faber-medium.onnx", "https://github.com/rhasspy/piper/releases/download/v1.0.0/pt_BR-faber-medium.onnx"),
    ("pt_BR-faber-medium.onnx.json", "https://github.com/rhasspy/piper/releases/download/v1.0.0/pt_BR-faber-medium.onnx.json"),
    ("pt_BR-livia-medium.onnx", "https://github.com/rhasspy/piper/releases/download/v1.0.0/pt_BR-livia-medium.onnx"),
    ("pt_BR-livia-medium.onnx.json", "https://github.com/rhasspy/piper/releases/download/v1.0.0/pt_BR-livia-medium.onnx.json"),
]

os.makedirs("models/piper", exist_ok=True)

for filename, url in voices:
    path = f"models/piper/{filename}"
    if os.path.exists(path):
        print(f"Já existe: {filename}")
        continue
    try:
        print(f"Baixando {filename}...")
        urllib.request.urlretrieve(url, path)
        size = os.path.getsize(path) / (1024*1024)
        print(f"OK: {filename} ({size:.1f} MB)")
    except Exception as e:
        print(f"ERRO {filename}: {e}")

print("Verificando arquivos:")
for f in os.listdir("models/piper"):
    p = os.path.join("models/piper", f)
    print(f"  {f}  {os.path.getsize(p)/1024/1024:.1f} MB")