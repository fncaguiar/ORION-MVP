"""Memória Eterna: integração com vault Obsidian local."""
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional


class ObsidianStore:
    def __init__(self, vault_path: str = None):
        self.vault_path = vault_path or os.getenv("OBSIDIAN_VAULT_PATH", "./orion_vault")
        # Garante que a pasta do vault existe
        Path(self.vault_path).mkdir(parents=True, exist_ok=True)
        # Pasta específica para notas do Orion
        self.orion_dir = Path(self.vault_path) / "Orion"
        self.orion_dir.mkdir(exist_ok=True)

    def _sanitize_filename(self, name: str) -> str:
        """Remove caracteres inválidos para nomes de arquivo."""
        return re.sub(r'[\\/*?:"<>|]', "", name).strip()

    def save_conversation(self, user_msg: str, assistant_msg: str, metadata: dict = None) -> str:
        """Salva uma conversa como nota no vault."""
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        title = self._sanitize_filename(user_msg[:50])
        filename = f"{timestamp}_{title}.md"
        filepath = self.orion_dir / "Conversas" / filename
        filepath.parent.mkdir(exist_ok=True)

        # Frontmatter com metadados
        frontmatter = "---\n"
        frontmatter += f"date: {datetime.now().isoformat()}\n"
        frontmatter += "type: conversation\n"
        if metadata:
            for key, value in metadata.items():
                frontmatter += f"{key}: {value}\n"
        frontmatter += "---\n\n"

        content = f"# {title}\n\n"
        content += f"**Usuário:** {user_msg}\n\n"
        content += f"**Orion:** {assistant_msg}\n"

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(frontmatter + content)

        return str(filepath)

    def save_fact(self, category: str, key: str, value: str) -> str:
        """Salva um fato na pasta de fatos do Orion."""
        fact_dir = self.orion_dir / "Fatos" / category
        fact_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{self._sanitize_filename(key)}.md"
        filepath = fact_dir / filename

        content = f"---\ncategory: {category}\nkey: {key}\nupdated: {datetime.now().isoformat()}\n---\n\n"
        content += f"# {key}\n\n{value}\n"

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return str(filepath)

    def read_facts(self) -> list[dict]:
        """Lê todos os fatos do vault."""
        facts = []
        facts_root = self.orion_dir / "Fatos"
        if not facts_root.exists():
            return facts
        for category_dir in facts_root.iterdir():
            if category_dir.is_dir():
                for note_file in category_dir.glob("*.md"):
                    with open(note_file, "r", encoding="utf-8") as f:
                        content = f.read()
                    # Extrai frontmatter
                    fm_match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
                    if fm_match:
                        # Extrai o valor (tudo após o frontmatter e título)
                        body = content[fm_match.end():].strip()
                        body = re.sub(r'^# .*\n', '', body).strip()
                        facts.append({
                            "category": category_dir.name,
                            "key": note_file.stem,
                            "value": body,
                        })
        return facts

    def search_notes(self, query: str, max_results: int = 5) -> list[str]:
        """Busca notas por palavra-chave (simples)."""
        results = []
        query_lower = query.lower()
        for root, dirs, files in os.walk(self.orion_dir):
            for file in files:
                if file.endswith(".md"):
                    filepath = Path(root) / file
                    try:
                        with open(filepath, "r", encoding="utf-8") as f:
                            content = f.read()
                        if query_lower in content.lower():
                            results.append(content[:500])
                            if len(results) >= max_results:
                                return results
                    except Exception:
                        continue
        return results