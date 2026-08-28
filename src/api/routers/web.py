"""Router de web fetch e utilitários web."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

from src.core.auth import get_current_user, User

router = APIRouter(prefix="/web", tags=["web"])


class WebFetchRequest(BaseModel):
    url: str


class WebFetchResponse(BaseModel):
    url: str
    title: str
    text: str
    summary: str = ""


@router.post("/fetch", response_model=dict)
async def web_fetch(req: dict):
    import httpx as _httpx
    from bs4 import BeautifulSoup
    import ipaddress
    import socket
    
    req = WebFetchRequest(**req)
    
    # SSRF Protection: bloquear IPs internos/privados
    def is_private_ip(url: str) -> bool:
        try:
            from httpx import URL
            parsed = URL(url)
            host = parsed.host
            if not host:
                return True
            ips = socket.getaddrinfo(host, None)
            for ip_info in ips:
                ip = ip_info[4][0]
                ip_obj = ipaddress.ip_address(ip)
                if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved:
                    return True
            return False
        except Exception:
            return True
    
    if is_private_ip(req.get("url", "")):
        raise HTTPException(status_code=403, detail="Acesso a IPs privados/locais não permitido")
    
    try:
        import httpx as _httpx
        from bs4 import BeautifulSoup
        async with _httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            resp = await client.get(req["url"], headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            title = soup.title.string.strip() if soup.title else req["url"]
            text = soup.get_text(separator="\n", strip=True)
            text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
            text = text[:50000]
            summary = text[:2000]
            return {"url": req["url"], "title": title, "text": text, "summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fetch error: {str(e)}")