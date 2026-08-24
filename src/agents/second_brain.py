"""SecondBrain — Memória Eterna com Obsidian Vault. Nunca esquece."""
from typing import Any, Dict, List
from datetime import datetime
import os
from pathlib import Path

from src.agents.base import Agent, AgentConfig
from src.agents.registry import AgentRegistry


@AgentRegistry.register("second_brain")
class SecondBrainAgent(Agent):
    def __init__(self, obsidian_store=None):
        super().__init__(AgentConfig(
            name="second_brain",
            description="Memoria Eterna ORION - armazena conversas, fatos, preferencias e aprendizados no Obsidian Vault. Nao esquecera nada.",
        ))
        self.store = obsidian_store
        self._daily_log = []
        self._learnings = []

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        action = params.get("action", "remember")
        category = params.get("category", "general")
        key = params.get("key", "")
        value = params.get("value", "")
        query = params.get("query", "")

        if action == "remember":
            return self._remember(category, key, value)
        elif action == "recall":
            return self._recall(query, category)
        elif action == "save_conversation":
            return self._save_conversation(
                params.get("user_msg", ""),
                params.get("assistant_msg", ""),
                params.get("metadata"),
            )
        elif action == "learn":
            return self._learn(value, params.get("source", ""))
        elif action == "daily_summary":
            return self._daily_summary()
        elif action == "search":
            return self._search(query)
        elif action == "stats":
            return self._stats()
        return {"error": f"Acao desconhecida: {action}"}

    def _remember(self, category: str, key: str, value: str) -> Dict:
        if not self.store:
            return {"status": "simulated", "memory": f"[{category}/{key}] {value[:200]}",
                    "note": "ObsidianStore nao injetado - usando memoria simulada"}
        try:
            path = self.store.save_fact(category, key, value)
            self._daily_log.append(f"[{datetime.now().strftime('%H:%M')}] Lembrado: {category}/{key}")
            return {"status": "saved", "path": str(path), "category": category, "key": key}
        except Exception as e:
            return {"error": str(e)}

    def _recall(self, query: str, category: str = "") -> Dict:
        if not self.store:
            return {"results": [], "note": "ObsidianStore nao disponivel"}
        facts = self.store.read_facts()
        if category:
            facts = [f for f in facts if f.get("category") == category]
        if query:
            query_lower = query.lower()
            facts = [f for f in facts
                     if query_lower in f.get("value", "").lower()
                     or query_lower in f.get("key", "").lower()
                     or query_lower in f.get("category", "").lower()]
        return {"results": facts[:10], "total": len(facts), "categories": list(set(f.get("category", "general") for f in facts[:10]))}

    def _save_conversation(self, user_msg: str, assistant_msg: str, metadata: Dict = None) -> Dict:
        if not self.store:
            return {"status": "simulated"}
        try:
            path = self.store.save_conversation(user_msg, assistant_msg, metadata)
            return {"status": "saved", "path": str(path)}
        except Exception as e:
            return {"error": str(e)}

    def _learn(self, insight: str, source: str = "") -> Dict:
        self._learnings.append({
            "timestamp": datetime.now().isoformat(),
            "insight": insight[:500],
            "source": source,
        })
        if self.store:
            try:
                self.store.save_fact(
                    "aprendizados",
                    f"insight_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    f"Fonte: {source}\n\n{insight}"
                )
            except Exception:
                pass
        return {"status": "learned", "total_learnings": len(self._learnings)}

    def _daily_summary(self) -> Dict:
        if not self.store:
            return {"summary": "Nenhum dado - ObsidianStore nao injetado"}
        facts = self.store.read_facts()
        categories = {}
        for f in facts:
            cat = f.get("category", "sem categoria")
            categories[cat] = categories.get(cat, 0) + 1
        return {
            "date": datetime.now().strftime("%Y%m%d"),
            "total_facts": len(facts),
            "categories": categories,
            "log": self._daily_log[-10:],
            "learnings_today": len(self._learnings),
        }

    def _search(self, query: str) -> Dict:
        if not self.store:
            return {"results": [], "note": "ObsidianStore nao disponivel"}
        try:
            notes = self.store.search_notes(query)
            return {"results": notes, "count": len(notes)}
        except Exception as e:
            return {"error": str(e)}

    def _stats(self) -> Dict:
        if not self.store:
            return {"total_conversations": 0, "total_facts": 0, "total_learnings": 0}
        facts = self.store.read_facts()
        facts_root = self.store.orion_dir / "Conversas" if hasattr(self.store, 'orion_dir') else None
        conv_count = 0
        if facts_root and facts_root.exists():
            conv_count = len(list(facts_root.glob("*.md")))
        return {
            "total_facts": len(facts),
            "total_conversations": conv_count,
            "total_learnings": len(self._learnings),
            "vault_path": self.store.vault_path if hasattr(self.store, 'vault_path') else "N/A",
            "categories": len(set(f.get("category", "geral") for f in facts)),
        }