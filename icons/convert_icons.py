#!/usr/bin/env python3
"""Converte SVG para ICO e PNG para o Tauri"""
import sys
import os

try:
    import cairosvg
except ImportError:
    print("Instalando cairosvg...")
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "cairosvg"], check=True)
    import cairosvg

from PIL import Image
import io

SVG_PATH = os.path.join(os.path.dirname(__file__), "icon.svg")
ICO_PATH = os.path.join(os.path.dirname(__file__), "icon.ico")
PNG_PATH = os.path.join(os.path.dirname(__file__), "icon.png")

# Sizes for ICO (Windows)
ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
# PNG for Linux/macOS
PNG_SIZE = (512, 512)

def convert():
    if not os.path.exists(SVG_PATH):
        print(f"SVG não encontrado: {SVG_PATH}")
        return False
    
    print(f"Convertendo {SVG_PATH}...")
    
    # Convert to PNG (largest size for reference)
    png_bytes = cairosvg.svg2png(
        url=SVG_PATH,
        output_width=PNG_SIZE[0],
        output_height=PNG_SIZE[1]
    )
    
    with open(PNG_PATH, "wb") as f:
        f.write(png_bytes)
    print(f"PNG salvo: {PNG_PATH} ({PNG_SIZE[0]}x{PNG_SIZE[1]})")
    
    # Create ICO with multiple sizes
    images = []
    for size in ICO_SIZES:
        png_data = cairosvg.svg2png(
            url=SVG_PATH,
            output_width=size[0],
            output_height=size[1]
        )
        img = Image.open(io.BytesIO(png_data))
        images.append(img)
    
    images[0].save(
        ICO_PATH,
        format="ICO",
        sizes=[(img.width, img.height) for img in images],
        append_images=images[1:]
    )
    print(f"ICO salvo: {ICO_PATH} com tamanhos: {ICO_SIZES}")
    
    return True

if __name__ == "__main__":
    try:
        convert()
        print("Conversão concluída com sucesso!")
    except Exception as e:
        print(f"Erro: {e}")
        sys.exit(1)