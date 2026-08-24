import urllib.request
import tarfile
import os

url = "https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-pt-br-edresson-low.tar.gz"
path = "models/piper/voice-pt-br-edresson-low.tar.gz"

os.makedirs("models/piper", exist_ok=True)

print(f"Baixando {url}...")
urllib.request.urlretrieve(url, path)
print(f"OK: {os.path.getsize(path)/1024/1024:.1f} MB")

print("Extraindo...")
with tarfile.open(path, "r:gz") as tar:
    tar.extractall("models/piper")
    print("Extraído:")
    for member in tar.getmembers():
        print(f"  {member.name}")

# Verificar arquivos extraídos
for root, dirs, files in os.walk("models/piper"):
    for f in files:
        p = os.path.join(root, f)
        print(f"  {p}  {os.path.getsize(p)/1024/1024:.1f} MB")