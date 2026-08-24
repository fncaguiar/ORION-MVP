"""TaskAgent — Decompoe tarefas complexas em sub-tarefas paralelas/sequenciais com monitoramento."""
import json
import re
from typing import Any, Dict, List
from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.config import settings
from src.core.llm import LLM, FallbackLLM


@AgentRegistry.register("task_agent")
class TaskAgent(Agent):
    def __init__(self, llm: LLM = None):
        super().__init__(AgentConfig(
            name="task_agent",
            description="Decompoe tarefas complexas em sub-tarefas e as executa com coordenacao paralela/sequencial",
        ))
        self.llm = llm
        self.executor_llm = FallbackLLM(settings.AGENT_FALLBACKS.get("aios_master", []))

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        task = params.get("task") or params.get("text") or params.get("description", "")
        user_context = params.get("context", "")
        max_parallel = params.get("max_parallel", 3)

        if not task:
            return {"error": "Descricao da tarefa nao fornecida."}

        plan = await self._decompose(task, user_context)
        if not plan or not plan.get("steps"):
            return {"error": "Nao foi possivel decompor a tarefa.", "raw_plan": plan}

        results = await self._execute_phases(plan["steps"], max_parallel)
        summary = await self._summarize(task, plan, results)

        return {
            "task": task,
            "plan": plan,
            "results": results,
            "summary": summary,
            "total_steps": len(plan.get("steps", [])),
            "completed_steps": sum(1 for r in results if r.get("status") == "completed"),
        }

    async def _decompose(self, task: str, context: str = "") -> Dict:
        ctx_block = f"\nContexto do usuario: {context}" if context else ""
        prompt = f"""Decomponha esta tarefa em passos logicos:

TAREFA: {task}{ctx_block}

Regras:
1. Produza passos em ordem logica de execucao
2. Cada passo deve ser autonomo e testavel
3. Passos com `depends_on: []` podem rodar em paralelo
4. Maximo 6 passos

Formato JSON:
{{
  "description": "Resumo do plano",
  "estimated_time": "5min",
  "steps": [
    {{
      "id": 1,
      "title": "nome do passo",
      "action": "descricao acionavel",
      "depends_on": [],
      "expected_output": "o que esperar"
    }}
  ]
}}"""

        try:
            text = await self.executor_llm.complete(prompt, max_tokens=800)
            match = re.search(r'\{[\s\S]*\}', text)
            if match:
                return json.loads(match.group(0))
        except (json.JSONDecodeError, Exception):
            pass

        return {
            "description": "Plano simplificado",
            "steps": [
                {"id": 1, "title": "Analisar", "description": f"Analisar: {task}",
                 "depends_on": [], "expected_output": "Analise"},
                {"id": 2, "title": "Executar", "description": f"Executar: {task}",
                 "depends_on": [1], "expected_output": "Resultado"},
                {"id": 3, "title": "Reportar", "description": f"Reportar: {task}",
                 "depends_on": [2], "expected_output": "Relatorio"},
            ],
        }

    async def _execute_phases(self, steps: List[Dict], max_parallel: int) -> List[Dict]:
        results = {step["id"]: {"step_id": step["id"],
                                "description": step.get("action") or step.get("title", ""),
                                "status": "pending"} for step in steps}
        completed = set()

        from collections import defaultdict
        phase_map = defaultdict(list)
        for step in steps:
            deps = tuple(sorted(step.get("depends_on", [])))
            phase_map[deps].append(step)

        for deps_key, phase_steps in sorted(phase_map.items()):
            import asyncio

            if deps_key:
                needed = [d for d in deps_key if d not in completed]
                if needed:
                    for d in needed:
                        results[d]["status"] = results[d].get("status", "failed")
                    continue

            tasks = []
            for step in phase_steps:
                tasks.append(self._execute_step(step))

            step_results = await asyncio.gather(*tasks, return_exceptions=True)

            for step, result in zip(phase_steps, step_results):
                sid = step["id"]
                if isinstance(result, Exception):
                    results[sid]["status"] = "failed"
                    results[sid]["error"] = str(result)
                else:
                    results[sid]["status"] = "completed"
                    results[sid]["output"] = result
                    completed.add(sid)

        return [results[s["id"]] for s in steps]

    async def _execute_step(self, step: Dict) -> str:
        desc = step.get("action") or step.get("title", "")
        expected = step.get("expected_output", "resultado")
        prompt = f"""Execute este passo:

Passo: {desc}
Saida experada: {expected}

Responda APENAS com o resultado da execucao em portugues, conciso."""

        try:
            return await self.executor_llm.complete(prompt, max_tokens=300)
        except Exception:
            return f"[Execucao simulada: {desc[:100]}]"

    async def _summarize(self, task: str, plan: Dict, results: List[Dict]) -> str:
        completed = [r for r in results if r.get("status") == "completed"]
        failed = [r for r in results if r.get("status") == "failed"]

        summary_text = "\n".join(
            f"Passo {r['step_id']} [{r['status']:>9}]: {r.get('output', r.get('description', ''))[:100]}"
            for r in results
        )

        prompt = f"""Resuma a execucao desta tarefa:

TAREFA: {task}
PASOS: {len(results)} (concluidos: {len(completed)}, falhas: {len(failed)})

DETALHES:
{summary_text}

Gere um resumo executivo em portugues (3-5 linhas) com:
- O que foi feito
- Resultados principais
- Proximos passos se necessario"""

        try:
            return await self.executor_llm.complete(prompt, max_tokens=400)
        except Exception:
            return f"Tarefa executada. {len(completed)}/{len(results)} passos concluidos."