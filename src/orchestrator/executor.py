import asyncio
from typing import Dict, Any
from src.agents.registry import AgentRegistry
from src.orchestrator.planner import Plan

class Executor:
    async def execute_plan(self, plan: Plan) -> Dict[int, Any]:
        results = {}

        async def run_step(idx: int, step):
            for dep_idx in step.depends_on:
                while dep_idx not in results:
                    await asyncio.sleep(0.1)

            agent_cls = AgentRegistry.get_agent(step.agent)
            if not agent_cls:
                results[idx] = {"error": f"Agente '{step.agent}' nao encontrado"}
                return

            if isinstance(agent_cls, type):
                agent = agent_cls()
            else:
                agent = agent_cls

            try:
                res = await asyncio.wait_for(
                    agent.execute(step.params),
                    timeout=getattr(agent, 'config', None) and agent.config.timeout or 30
                )
                results[idx] = res
            except Exception as e:
                results[idx] = {"error": str(e)}

        tasks = [run_step(i, step) for i, step in enumerate(plan.steps)]
        await asyncio.gather(*tasks)
        return results