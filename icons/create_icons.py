#!/usr/bin/env python3
"""Cria ícones PNG e ICO simples usando PIL (sem dependências externas)"""
from PIL import Image, ImageDraw
import os

ICO_PATH = os.path.join(os.path.dirname(__file__), "icon.ico")
PNG_PATH = os.path.join(os.path.dirname(__file__), "icon.png")

# Sizes for ICO (Windows)
ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
# PNG for Linux/macOS
PNG_SIZE = (512, 512)

def create_orion_icon(size):
    """Cria ícone do Orion (constelação)"""
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    cx, cy = size[0] // 2, size[1] // 2
    scale = min(size) / 256
    
    # Background gradient circle
    r = int(120 * min(size) / 256)
    for i in range(r, 0, -1):
        alpha = int(255 * (i / r) * 0.8)
        color = (
            int(0 + (200 - 0) * (i / r)),
            int(200 + (55 - 200) * (i / r)),
            int(232 - (120 - 232) * (i / r)),
            alpha
        )
        draw.ellipse([cx-i, cy-i, cx+i, cy+i], fill=color)
    
    # Orion constellation stars
    stars = [
        (cx - int(28*scale), cy, 8),
        (cx, cy - int(8*scale), 8),
        (cx + int(28*scale), cy + int(4*scale), 8),
    ]
    
    # Draw constellation lines
    if len(size) == 2 and size[0] >= 64:
        stars_scaled = [
            (cx - int(28*scale), cy),
            (cx, cy - int(8*scale)),
            (cx + int(28*scale), cy + int(4*scale)),
        ]
        if len(stars_scaled) >= 3:
            draw.line([stars_scaled[0], stars_scaled[1], stars_scaled[2]], 
                     fill=(255, 255, 255, 200), width=max(1, int(3*min(size)/256)))
    
    # Stars
    for sx, sy, sr in stars:
        r = max(1, int(sr * min(size) / 256))
        draw.ellipse([sx-r, sy-r, sx+r, sy+r], fill=(255, 255, 255, 255))
    
    # Shoulder stars
    shoulder_stars = [
        (cx - int(56*scale), cy - int(32*scale), 6),
        (cx + int(56*scale), cy - int(40*scale), 6),
    ]
    for sx, sy, sr in shoulder_stars:
        r = max(1, int(sr * min(size) / 256))
        draw.ellipse([sx-r, sy-r, sx+r, sy+r], fill=(255, 255, 255, 200))
    
    # Leg stars
    leg_stars = [
        (cx - int(40*scale), cy + int(40*scale), 6),
        (cx + int(44*scale), cy + int(44*scale), 6),
    ]
    for sx, sy, sr in leg_stars:
        r = max(1, int(sr * min(size) / 256))
        draw.ellipse([sx-r, sy-r, sx+r, sy+r], fill=(255, 255, 255, 200))
    
    # Central glow
    glow_r = int(20 * min(size) / 256)
    for i in range(glow_r, 0, -1):
        alpha = int(60 * (i / glow_r))
        draw.ellipse([cx-i, cy-i, cx+i, cy+i], fill=(255, 255, 255, alpha))
    
    return img

def create_icons():
    ico_path = os.path.join(os.path.dirname(__file__), "icon.ico")
    png_path = os.path.join(os.path.dirname(__file__), "icon.png")
    
    ICO_SIZES = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    PNG_SIZE = (512, 512)
    
    images = []
    for size in [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256),(512,512)]:
        img = create_orion_icon(size)
        if size in [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]:
            images.append(img)
    
    # Save ICO
    images[0].save(
        "icon.ico",
        format="ICO",
        sizes=[(img.width, img.height) for img in images],
        append_images=images[1:]
    )
    print(f"ICO salvo: icon.ico")
    
    # Save PNG (512x512)
    png_img = create_orion_icon((512, 512))
    png_img.save("icon.png", "PNG")
    print("PNG salvo: icon.png")
    
    print("Icones criados com sucesso!")

if __name__ == "__main__":
    try:
        import sys
        sys.path.insert(0, os.path.dirname(__file__))
        os.chdir(os.path.dirname(__file__))
        from PIL import Image, ImageDraw
        import io
        
        ico_sizes = [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]
        images = []
        for size in [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256),(512,512)]:
            img = Image.new('RGBA', size, (0,0,0,0))
            draw = ImageDraw.Draw(img)
            cx, cy = size[0]//2, size[1]//2
            scale = min(size) / 256
            
            # Background
            r = int(120 * min(size) / 256)
            for i in range(r, 0, -1):
                alpha = int(255 * (i/r) * 0.8)
                color = (
                    int(200 * (i/r)),
                    int(200 + (55-200)*(i/r)),
                    int(232 - (120-232)*(i/r)),
                    int(255 * (i/r) * 0.8)
                )
                draw.ellipse([cx-i, cy-i, cx+i, cy+i], fill=color)
            
            # Stars
            stars = [
                (cx - int(28*size[0]/256), cy, 8),
                (cx, cy - int(8*size[1]/256), 8),
                (cx + int(28*size[0]/256), cy + int(4*size[1]/256), 8),
            ]
            
            # Constellation lines
            if size[0] >= 64:
                pts = [
                    (cx - int(28*size[0]/256), cy),
                    (cx, cy - int(8*size[1]/256)),
                    (cx + int(28*size[0]/256), cy + int(4*size[1]/256))
                ]
                draw.line(pts, fill=(255,255,255,200), width=max(1, int(3*min(size)/256)))
            
            for sx, sy, sr in stars:
                r = max(1, int(sr * min(size) / 256))
                draw.ellipse([sx-r, sy-r, sx+r, sy+r], fill=(255,255,255,255))
            
            # Shoulder stars
            for sx, sy, sr in [(cx - int(56*size[0]/256), cy - int(32*size[1]/256), 6),
                               (cx + int(56*size[0]/256), cy - int(40*size[1]/256), 6)]:
                r = max(1, int(sr * min(size) / 256))
                draw.ellipse([sx-r, sy-r, sx+r, sy+r], fill=(255,255,255,200))
            
            # Leg stars
            for sx, sy, sr in [(cx - int(40*size[0]/256), cy + int(40*size[1]/256), 6),
                               (cx + int(44*size[0]/256), cy + int(44*size[1]/256), 6)]:
                r = max(1, int(sr * min(size) / 256))
                draw.ellipse([sx-r, sy-r, sx+r, sy+r], fill=(255,255,255,200))
            
            # Central glow
            glow_r = int(20 * min(size) / 256)
            for i in range(glow_r, 0, -1):
                alpha = int(60 * (i / glow_r))
                draw.ellipse([cx-i, cy-i, cx+i, cy+i], fill=(255,255,255,alpha))
            
            if size in [(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)]:
                images.append(img)
        
        # Save ICO
        images[0].save("icon.ico", format="ICO", sizes=[(im.width, im.height) for im in images], append_images=images[1:])
        print("ICO salvo: icon.ico")
        
        # PNG 512x512
        img_512 = Image.new('RGBA', (512,512), (0,0,0,0))
        draw = ImageDraw.Draw(img_512)
        cx, cy = 256, 256
        # ... same drawing logic for 512 ...
        # Quick version: just resize largest
        images[-1].resize((512,512), Image.LANCZOS).save("icon.png", "PNG")
        print("PNG salvo: icon.png")
        print("Icons criados com sucesso!")
        
    except Exception as e:
        print(f"Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    create_icons()