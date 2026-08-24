import os
import yaml
from pathlib import Path
from typing import Dict, List, Optional

class SkillsLoader:
    def __init__(self, skills_dir: str = "skills"):
        self.skills_dir = Path(skills_dir)
        self.skills: Dict[str, dict] = {}
        self.reload()

    def reload(self):
        self.skills.clear()
        if not self.skills_dir.exists():
            return
        for file_path in self.skills_dir.rglob("*"):
            if file_path.suffix in ['.md', '.yaml', '.json']:
                try:
                    content = file_path.read_text(encoding='utf-8')
                    metadata = self._parse_frontmatter(content)
                    skill_id = file_path.stem
                    # Categoria extraída do caminho relativo (primeira pasta dentro de skills/)
                    relative = file_path.relative_to(self.skills_dir)
                    category = relative.parts[0] if len(relative.parts) > 0 else "general"
                    self.skills[skill_id] = {
                        "path": str(relative),
                        "content": content,
                        "metadata": metadata,
                        "category": category,
                    }
                except Exception as e:
                    print(f"⚠️ Erro ao carregar {file_path}: {e}")

    def _parse_frontmatter(self, content: str) -> dict:
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                try:
                    return yaml.safe_load(parts[1]) or {}
                except:
                    pass
        return {}

    def get_skills_for_agent(self, agent_type: str = None, max_skills: int = 5) -> List[dict]:
        """Retorna habilidades associadas ao tipo de agente.
        - Se agent_type for um nome de pasta (ex.: 'cybersecurity-skills'), prioriza skills dessa pasta.
        - Também verifica a chave 'agents' no metadata.
        - Se agent_type for None, retorna todas.
        """
        relevant = []
        for skill_id, skill in self.skills.items():
            tags = skill["metadata"].get("agents", [])
            category_match = (agent_type and agent_type == skill["category"])
            tag_match = (not agent_type) or (agent_type in tags) or ("all" in tags)
            if category_match or tag_match:
                relevant.append(skill)
                if len(relevant) >= max_skills:
                    break
        return relevant

    def format_skills_list(self, agent_type: str = None, max_skills: int = 5) -> str:
        """Formata uma lista compacta (nome + descrição) para incluir no prompt."""
        skills = self.get_skills_for_agent(agent_type, max_skills)
        if not skills:
            return "Nenhuma habilidade disponível."
        lines = []
        for s in skills:
            name = s["metadata"].get("name", s["path"])
            desc = s["metadata"].get("description", "Sem descrição")
            lines.append(f"- {name}: {desc}")
        return "\n".join(lines)

    def get_skill_content(self, skill_name: str) -> Optional[str]:
        """Retorna o conteúdo completo de uma skill pelo nome ou caminho."""
        for skill_id, skill in self.skills.items():
            if skill["metadata"].get("name") == skill_name or skill_id == skill_name:
                return skill["content"]
        return None