"""Orquestrador do Mega Brain: coordena o debate entre 3 especialistas."""
import asyncio
import time
from src.mega_brain.critic import CriticAgent
from src.mega_brain.advocate import AdvocateAgent
from src.mega_brain.synthesizer import SynthesizerAgent


class MegaBrain:
    def __init__(self):
        self.critic = CriticAgent()
        self.advocate = AdvocateAgent()
        self.synthesizer = SynthesizerAgent()

    async def debate(self, user_input: str, plan: dict, context: str) -> dict:
        """Executa o debate entre os 3 agentes em paralelo e retorna a síntese."""
        t_start = time.time()
        print("🧠 Mega Brain: Iniciando debate entre especialistas...")

        # Executa crítico e advogado em paralelo
        critic_task = self.critic.analyze(user_input, plan, context)
        advocate_task = self.advocate.challenge(user_input, plan, context)

        critic_view, advocate_view = await asyncio.gather(critic_task, advocate_task)

        print(f"✅ Crítico e Advogado concluíram em {time.time()-t_start:.1f}s. Sintetizando...")

        # Sintetizador integra as visões
        synthesis = await self.synthesizer.integrate(
            user_input, plan, critic_view, advocate_view, context
        )

        print(f"✅ Mega Brain total: {time.time()-t_start:.1f}s")

        return {
            "critic_view": critic_view,
            "advocate_view": advocate_view,
            "synthesis": synthesis,
            "original_plan": plan,
        }