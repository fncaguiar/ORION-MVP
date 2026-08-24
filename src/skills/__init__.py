from .loader import SkillsLoader

# Instância global (singleton) – será importada por todo o projeto
skills_loader = SkillsLoader(skills_dir="skills")