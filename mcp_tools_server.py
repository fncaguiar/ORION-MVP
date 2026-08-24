#!/usr/bin/env python3
"""Servidor MCP via stdio — expõe ferramentas do sistema como um MCP server.
Roda como subprocesso (integration test e exemplo real)."""
import os
import sys
import json
import shutil
from datetime import datetime
from pathlib import Path

from mcp.server import MCPServer

mcp = MCPServer("google-like-tools")


@mcp.tool()
def search_files(directory: str, pattern: str = "*") -> str:
    """Lista arquivos em um diretório com o padrão especificado."""
    import glob
    try:
        files = glob.glob(os.path.join(directory, pattern))
        result = [os.path.relpath(f, directory) for f in files[:50]]
        return "\n".join(result) if result else "Nenhum arquivo encontrado."
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool()
def read_file(path: str) -> str:
    """Lê o conteúdo de um arquivo de texto. Máximo 5000 caracteres."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read(5000)
        return content
    except Exception as e:
        return f"Erro ao ler arquivo: {e}"


@mcp.tool()
def disk_usage(directory: str = ".") -> str:
    """Retorna o espaço total, usado e livre do disco em GB."""
    try:
        usage = shutil.disk_usage(directory)
        total_gb = usage.total / (1024 ** 3)
        used_gb = usage.used / (1024 ** 3)
        free_gb = usage.free / (1024 ** 3)
        return f"Total: {total_gb:.1f} GB | Usado: {used_gb:.1f} GB | Livre: {free_gb:.1f} GB"
    except Exception as e:
        return f"Erro: {e}"


@mcp.tool()
def system_info() -> str:
    """Retorna informações do sistema operacional e Python."""
    info = {
        "os": sys.platform,
        "python_version": sys.version.split()[0],
        "cwd": os.getcwd(),
        "time": datetime.now().isoformat(),
    }
    return "\n".join(f"{k}: {v}" for k, v in info.items())


@mcp.resource("health://ping")
def ping() -> str:
    return "pong"


if __name__ == "__main__":
    mcp.run(transport="stdio")