"""ResearchAgent — Deep Research multi-passo com fontes e análise cruzada."""
import re
import json
from typing import Any, Dict, List

import httpx

from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry
from src.core.config import settings
from src.core.llm import LLM, FallbackLLM


@AgentRegistry.register("research_agent")
class ResearchAgent(Agent):
    def __init__(self, llm: LLM = None):
        super().__init__(AgentConfig(
            name="research_agent",
            description="Pesquisa profunda: busca na web, extrai conteudo, analisa fontes e gera relatorio estruturado",
        ))
        self.llm = llm
        self.analyst_llm = FallbackLLM(settings.AGENT_FALLBACKS.get("analyst", []))

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        topic = params.get("topic") or params.get("query") or params.get("text", "")
        depth = params.get("depth", 3)

        if not topic:
            return {"error": "Topico de pesquisa nao fornecido."}

        result = {
            "topic": topic,
            "sources": [],
            "analysis": "",
            "conclusion": "",
            "confidence": "baixa",
            "steps_completed": [],
        }

        result["steps_completed"].append("web_search")
        search_results = await self._search_web(topic, max_results=5)
        if not search_results:
            result["error"] = "Nenhum resultado encontrado na busca web."
            return result

        result["steps_completed"].append("content_extraction")
        source_data = []
        for item in search_results[:depth]:
            url = item.get("url", "")
            title = item.get("title", "")
            content = await self._fetch_url(url) if url else ""
            source_data.append({
                "title": title,
                "url": url,
                "content": content[:3000] if content else item.get("content", item.get("summary", "")),
            })

        result["steps_completed"].append("source_analysis")
        analyses = []
        for src in source_data:
            analysis = await self._analyze_source(src, topic)
            analyses.append({**src, "analysis": analysis})
        result["sources"] = analyses

        result["steps_completed"].append("cross_reference")
        synthesis = await self._synthesize(topic, analyses)
        result["analysis"] = synthesis.get("analysis", "")
        result["conclusion"] = synthesis.get("conclusion", "")
        result["confidence"] = synthesis.get("confidence", "media")

        result["steps_completed"].append("final_report")
        report = await self._generate_report(topic, result)
        result["report"] = report

        return result

    async def _search_web(self, query: str, max_results: int = 5) -> List[Dict]:
        if settings.TAVILY_API_KEY:
            try:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(
                        "https://api.tavily.com/search",
                        json={"api_key": settings.TAVILY_API_KEY, "query": query, "max_results": max_results},
                        timeout=20,
                    )
                    return resp.json().get("results", [])
            except Exception:
                pass
        return [{"title": query, "url": "", "content": f"Simulacao: {query}",
                 "summary": f"Resultados simulados para '{query}'"}]

    async def _fetch_url(self, url: str) -> str:
        if not url:
            return ""
        try:
            async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
                resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
                if resp.status_code == 200:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(resp.text, "html.parser")
                    for tag in soup(["script", "style", "nav", "footer", "header"]):
                        tag.decompose()
                    text = soup.get_text(separator="\n", strip=True)
                    return "\n".join(l for l in text.splitlines() if l.strip())[:5000]
        except Exception:
            pass
        return ""

    async def _analyze_source(self, source: Dict, topic: str) -> str:
        prompt = f"""Analise esta fonte sobre "{topic}":

Titulo: {source.get('title', '')}
Conteudo: {source.get('content', '')[:2000]}

Responda em portugues:
1. Informacao principal
2. Nivel de confianca (alta/media/baixa)
3. Vieses ou contradicoes
4. Contribuicao para o topico"""

        try:
            return await self.analyst_llm.complete(prompt, max_tokens=400)
        except Exception:
            return f"[Analise indisponivel]"

    async def _synthesize(self, topic: str, analyses: List[Dict]) -> Dict:
        summaries = "\n".join(
            f"**Fonte {i+1}:** {a['title']}\n  Analise: {a.get('analysis', 'N/A')[:300]}"
            for i, a in enumerate(analyses)
        )
        prompt = f"""Sintetize {len(analyses)} fontes sobre "{topic}":

{summaries}

3 partes:
1. Analise: convergencias entre fontes
2. Conclusao: resposta consolidada
3. Confianca: alta/media/baixa

Formato JSON: {{"analysis":"...","conclusion":"...","confidence":"media"}}
Responda em portugues."""

        try:
            text = await self.llm.complete(prompt, max_tokens=600)
            return self._parse_json(text, {"analysis": summaries[:500],
                                           "conclusion": "Analise inconclusiva",
                                           "confidence": "baixa"})
        except Exception:
            return {"analysis": summaries[:500], "conclusion": "Erro", "confidence": "baixa"}

    async def _generate_report(self, topic: str, research: Dict) -> str:
        sources_text = "\n".join(
            f"- [{s['title']}]({s['url']}) " if s.get('url') else f"- {s['title']}"
            for s in research.get("sources", [])[:3]
        )
        prompt = f"""Formate um relatorio de pesquisa estruturado:

Topico: {topic}
Conclusao: {research.get('conclusion', '')}
Confianca: {research.get('confidence', 'media')}
Fontes consultadas: {len(research.get('sources', []))}

Analise: {research.get('analysis', '')[:500]}
Steps: {', '.join(research.get('steps_completed', []))}

Formato Markdown com titulos ##, em portugues profissional."""

        try:
            return await self.llm.complete(prompt, max_tokens=800)
        except Exception:
            return f"## Relatorio: {topic}\n\nPesquisa concluida com {len(research.get('sources', []))} fontes."

    def _parse_json(self, text: str, default: Dict = None) -> Dict:
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        return default or {}