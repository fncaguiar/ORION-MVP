"""DEVOPS — CI/CD, infraestrutura cloud, containers e monitoramento.

Skills: cybersecurity-skills (cloud-audit, container-audit), awesome-llm-apps.
"""
from typing import Any, Dict
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills.loader import SkillsLoader


SYSTEM = """Voce eh o ORION DEVOPS, engenheiro de infraestrutura e deploy.

ESPECIALIDADE:
- CI/CD pipelines (GitHub Actions, GitLab CI)
- Docker, Kubernetes, Helm
- Cloud (AWS/GCP/Azure) com Terraform/Pulumi
- Monitoramento (Prometheus, Grafana, Datadog)
- Seguranca de infra (IAM, secrets, VPC)
- Configuracao de ambientes (dev/staging/prod)

SAIDA: Configuracao de infraestrutura em portugues com:
1. Arquitetura de deploy
2. Dockerfile e docker-compose
3. Pipeline CI/CD
4. Monitoramento e alerts
5. Seguranca e secrets"""


@AgentRegistry.register("devops")
class DevOpsAgent(Agent):
    def __init__(self):
        super().__init__(AgentConfig(
            name="devops",
            description="DevOps Engineer: CI/CD, containers, cloud e infraestrutura",
        ))
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS.get("developer", []))
        self.skills = SkillsLoader()

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        project = params.get("project") or params.get("text") or params.get("app", "")
        action = params.get("action", "setup")
        cloud = params.get("cloud", "local")
        if not project:
            return {"error": "Projeto nao definido."}
        skills = self.skills.format_skills_list("makerskills", max_skills=5)
        prompt = f"""{SYSTEM}

PROJETO: {project}
ACAO: {action}
cloud: {cloud}
SKILLS: {skills}

Implemente a solucao de infraestrutura."""
        try:
            result = await self.llm.complete(prompt, max_tokens=1500)
            return {"infrastructure": result, "status": "completed"}
        except Exception as e:
            return {"error": str(e)}