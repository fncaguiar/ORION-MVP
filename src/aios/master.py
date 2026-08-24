"""AIOS Master: coordenador de squads usando OpenRouter e skills."""
import asyncio
import json
from pathlib import Path
from typing import Dict, Any
import httpx
from src.core.llm import FallbackLLM
from src.core.config import settings
from src.skills import skills_loader   # ← acesso às skills


class AIOSMaster:
    def __init__(self, roster_path: str = None):
        if roster_path is None:
            roster_path = Path(__file__).parent / "agent_roster.json"
        with open(roster_path, "r", encoding="utf-8") as f:
            self.roster = json.load(f)
        self.llm = FallbackLLM(settings.AGENT_FALLBACKS["aios_master"])

    async def _call_agent(self, agent: dict, task: str) -> Dict[str, Any]:
        url = agent.get("webhook_url", "")
        agent_type = agent.get("id", "general")

        # Obtém lista de skills relevantes para este tipo de agente
        skills_list = skills_loader.format_skills_list(agent_type, max_skills=5)
        task_with_skills = f"Skills disponíveis:\n{skills_list}\n\nTarefa: {task}"

        if not url:
            # Simulação: exibe as skills que seriam usadas
            return {
                "agent": agent["id"],
                "success": True,
                "result": f"[Simulação] Skills disponíveis: {skills_list}\nTarefa: {task}"
            }
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    url,
                    json={"task": task_with_skills},   # envia task enriquecida
                    timeout=agent.get("timeout", 30)
                )
                resp.raise_for_status()
                return resp.json()
        except Exception as e:
            return {"agent": agent["id"], "success": False, "error": str(e)}

    async def execute_project(
        self,
        project_description: str,
        squad: list[dict],
        context: str = ""
    ) -> Dict[str, Any]:
        print(f"🚀 AIOS Master: Iniciando projeto com {len(squad)} agentes.")
        
        agent_names = ", ".join([a["name"] for a in squad])
        prompt = f"""Você é o AIOS Master. Divida o seguinte projeto em tarefas específicas e atribua a agentes.
Agentes disponíveis: {agent_names}
Projeto: {project_description}
Retorne APENAS um JSON no formato:
{{"tasks": [{{"agent": "nome_do_agente", "task": "descrição da tarefa"}}]}}
"""
        response = await self.llm.complete(prompt, max_tokens=500)
        
        try:
            import re
            json_match = re.search(r'\{[\s\S]*\}', response)
            plan = json.loads(json_match.group(0)) if json_match else {"tasks": []}
        except Exception:
            plan = {"tasks": []}

        tasks = plan.get("tasks", [])
        if not tasks:
            tasks = [{"agent": a["name"], "task": project_description} for a in squad]

        agent_map = {a["name"].lower(): a for a in squad}

        async def run_task(task_item):
            agent_name = task_item["agent"].lower()
            agent = agent_map.get(agent_name)
            if not agent:
                for a in squad:
                    if a["id"] == task_item["agent"] or agent_name in a["name"].lower():
                        agent = a
                        break
            if not agent:
                return {"agent": task_item["agent"], "error": "Agente não encontrado na squad"}
            result = await self._call_agent(agent, task_item["task"])
            return {"agent": agent["id"], "task": task_item["task"], "result": result}

        results = await asyncio.gather(*[run_task(t) for t in tasks])

        success_count = sum(
            1 for r in results
            if isinstance(r.get("result"), dict) and r["result"].get("success", False)
        )
        print(f"✅ AIOS Master: Projeto concluído. {success_count}/{len(results)} tarefas com sucesso.")
        
        return {
            "project": project_description,
            "squad": [a["id"] for a in squad],
            "tasks_results": results,
            "summary": f"{success_count} de {len(results)} tarefas concluídas com sucesso.",
        }