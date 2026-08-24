"""Cliente LLM unificado — três endpoints: Anthropic, OpenRouter (tunel) e Localhost."""
import json

import httpx
from src.core.config import settings

VALID_MODEL_IDS = {m["id"] for m in settings.AVAILABLE_MODELS}


def _parse_sse_text(body: str) -> str | None:
    """Extrai texto de respostas SSE (data: {...} chunks), ex.: túnel 9router."""
    if not isinstance(body, str):
        return None
    parts = []
    for line in body.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if payload == "[DONE]":
            continue
        try:
            chunk = json.loads(payload)
        except (ValueError, TypeError):
            continue
        try:
            delta = chunk["choices"][0].get("delta") or {}
            text = delta.get("content")
            if text:
                parts.append(text)
        except (KeyError, IndexError, TypeError):
            pass
    return "".join(parts) if parts else None


def _extract_text(data) -> str | None:
    """Extrai texto da resposta, suporta múltiplos formatos de API e SSE streaming."""
    if isinstance(data, str):
        return _parse_sse_text(data)
    if not isinstance(data, dict):
        return None
    if not isinstance(data, dict):
        return None

    # Anthropic: {"content": [{"type": "text", "text": "..."}]}
    try:
        parts = data["content"]
        if isinstance(parts, list):
            texts = [p["text"] for p in parts if isinstance(p, dict) and p.get("type") == "text"]
            if texts:
                return "".join(texts)
    except (KeyError, TypeError):
        pass

    # Anthropic simplificado: {"content": {"text": "..."}} ou {"content": "..."}
    try:
        val = data["content"]
        if isinstance(val, str):
            return val
        if isinstance(val, dict) and "text" in val:
            return val["text"]
    except (KeyError, TypeError):
        pass

    # OpenAI/OpenRouter: {"choices": [{"message": {"content": "..."}}]}
    try:
        msg = data["choices"][0].get("message") or data["choices"][0]
        if isinstance(msg, dict) and "content" in msg:
            return msg["content"]
    except (KeyError, IndexError, TypeError):
        pass

    # OpenAI/OpenRouter texto simples: {"choices": [{"text": "..."}]}
    try:
        return data["choices"][0]["text"]
    except (KeyError, IndexError, TypeError):
        pass

    # Formatos diretos
    for field in ("response", "text"):
        try:
            val = data[field]
            if isinstance(val, str):
                return val
        except KeyError:
            continue

    return None


def _resolve_model(model_id: str) -> str:
    """Se o modelo é inválido, tenta encontrar um similar ou usa o primary."""
    if model_id in VALID_MODEL_IDS:
        return model_id
    lower = model_id.lower()
    for valid in VALID_MODEL_IDS:
        if valid.lower() == lower:
            print(f"Modelo '{model_id}' normalizado para '{valid}'")
            return valid
    for valid in VALID_MODEL_IDS:
        if valid.lower().replace("-", "").replace("_", "") == lower.replace("-", "").replace("_", ""):
            print(f"Modelo '{model_id}' normalizado para '{valid}' (fuzzy)")
            return valid
    fallback = settings.PRIMARY_LLM_MODEL
    print(f"Modelo '{model_id}' nao encontrado. Usando fallback: '{fallback}'")
    return fallback


class LLM:
    def __init__(self, model: str = None):
        raw = model or settings.PRIMARY_LLM_MODEL
        self.model = _resolve_model(raw)
        self.endpoints = []

        if settings.OPENROUTER_PRIMARY_BASE_URL:
            self.endpoints.append({
                "url": f"{settings.OPENROUTER_PRIMARY_BASE_URL}/messages",
                "type": "anthropic",
                "api_key": settings.get_api_key_for_endpoint("anthropic")
            })

        if settings.OPENROUTER_SECONDARY_BASE_URL:
            self.endpoints.append({
                "url": f"{settings.OPENROUTER_SECONDARY_BASE_URL}/chat/completions",
                "type": "openrouter",
                "api_key": settings.get_api_key_for_endpoint("openrouter")
            })

        if settings.OPENROUTER_TERTIARY_BASE_URL:
            self.endpoints.append({
                "url": f"{settings.OPENROUTER_TERTIARY_BASE_URL}/chat/completions",
                "type": "local",
                "api_key": settings.get_api_key_for_endpoint("local")
            })

        if not self.endpoints:
            raise ValueError("Nenhum endpoint configurado.")

    async def stream_complete(self, prompt: str, max_tokens: int = 1024, timeout: int = 60):
        """Gera tokens incrementalmente (streaming SSE)."""
        last_exception = None
        for ep in self.endpoints:
            if ep["type"] == "anthropic":
                payload = {
                    "model": self.model,
                    "max_tokens": max_tokens,
                    "stream": True,
                    "messages": [{"role": "user", "content": prompt}],
                }
                headers = {
                    "x-api-key": ep["api_key"],
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                }
                stream_parser = self._parse_anthropic_stream
            else:
                model_for_endpoint = self.model
                if self.model.startswith("claude-") and "/" not in self.model:
                    model_for_endpoint = f"anthropic/{self.model}"
                payload = {
                    "model": model_for_endpoint,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": max_tokens,
                    "temperature": 0.2,
                    "stream": True,
                }
                headers = {
                    "Authorization": f"Bearer {ep['api_key']}",
                    "Content-Type": "application/json",
                }
                stream_parser = self._parse_openai_stream

            try:
                async with httpx.AsyncClient(timeout=timeout) as client:
                    async with client.stream("POST", ep["url"], headers=headers, json=payload) as resp:
                        print(f">> {ep['url']} streaming -> HTTP {resp.status_code}")
                        if resp.status_code != 200:
                            text = await resp.aread()
                            print(f"   Erro stream: {text[:200]}")
                            resp.raise_for_status()
                        async for chunk in stream_parser(resp):
                            yield chunk
                        return
            except Exception as e:
                print(f"   Streaming {ep['url']} falhou: {type(e).__name__}: {e}")
                last_exception = e
                continue

        if self.model != settings.PRIMARY_LLM_MODEL:
            old = self.model
            self.model = settings.PRIMARY_LLM_MODEL
            print(f"Streaming: modelo '{old}' falhou; tentando fallback primário '{self.model}'...")
            try:
                async for chunk in self.stream_complete(prompt, max_tokens, timeout):
                    yield chunk
                return
            finally:
                self.model = old

        raise last_exception or Exception("Todos os endpoints falharam no streaming.")

    async def _parse_anthropic_stream(self, resp):
        """Parse Anthropic SSE stream: content_block_delta -> text_delta"""
        async for line in resp.aiter_lines():
            line = line.strip()
            if not line or not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                chunk = json.loads(data)
                # Formato: {"type": "content_block_delta", "delta": {"type": "text_delta", "text": "..."}}
                if chunk.get("type") == "content_block_delta":
                    delta = chunk.get("delta", {})
                    if delta.get("type") == "text_delta":
                        text = delta.get("text", "")
                        if text:
                            yield text
                # Também captura message_delta (final)
                elif chunk.get("type") == "message_delta":
                    delta = chunk.get("delta", {})
                    if isinstance(delta, dict) and delta.get("content"):
                        yield delta.get("content", "")
            except (json.JSONDecodeError, KeyError):
                pass

    async def _parse_openai_stream(self, resp):
        async for line in resp.aiter_lines():
            line = line.strip()
            if not line or not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                chunk = json.loads(data)
                delta = chunk.get("choices", [{}])[0].get("delta", {})
                content = delta.get("content")
                if content:
                    yield content
            except (json.JSONDecodeError, KeyError, IndexError):
                pass

    async def complete(self, prompt: str, max_tokens: int = 1024, timeout: int = 60) -> str:
        last_exception = None
        for ep in self.endpoints:
            if ep["type"] == "anthropic":
                payload = {
                    "model": self.model,
                    "max_tokens": max_tokens,
                    "stream": False,
                    "messages": [{"role": "user", "content": prompt}],
                }
                headers = {
                    "x-api-key": ep["api_key"],
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                }
            else:
                model_for_endpoint = self.model
                if self.model.startswith("claude-") and "/" not in self.model:
                    model_for_endpoint = f"anthropic/{self.model}"
                payload = {
                    "model": model_for_endpoint,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": max_tokens,
                    "temperature": 0.2,
                    "stream": False,
                }
                headers = {
                    "Authorization": f"Bearer {ep['api_key']}",
                    "Content-Type": "application/json",
                }
            try:
                async with httpx.AsyncClient() as client:
                    resp = await client.post(ep["url"], headers=headers, json=payload, timeout=timeout)
                    print(f">> {ep['url']} -> HTTP {resp.status_code}")
                    if resp.status_code != 200:
                        print(f"   Resposta: {resp.text[:200]}")
                    resp.raise_for_status()
                    try:
                        data = resp.json()
                    except ValueError:
                        data = resp.text
                    content = _extract_text(data)
                    if content:
                        return content
                    if isinstance(data, dict):
                        print(f"   Formato nao reconhecido: {list(data.keys())[:5]}")
                    last_exception = KeyError(f"Formato desconhecido")
                    continue
            except Exception as e:
                print(f"   Endpoint {ep['url']} falhou: {type(e).__name__}")
                last_exception = e
                continue

        # Fallback: se o modelo selecionado falhou em todos os endpoints,
        # tenta uma vez com o modelo primário (claude-opus-5).
        if self.model != settings.PRIMARY_LLM_MODEL:
            old = self.model
            self.model = settings.PRIMARY_LLM_MODEL
            print(f"Modelo '{old}' falhou em todos os endpoints; tentando fallback primário '{self.model}'...")
            try:
                return await self.complete(prompt, max_tokens=max_tokens, timeout=timeout)
            finally:
                self.model = old

        raise last_exception or Exception("Todos os endpoints falharam.")

    def _build_tools_anthropic(self, tools: list) -> list:
        result = []
        for t in tools:
            entry = {
                "name": t["name"],
                "description": t.get("description", ""),
                "input_schema": t.get("inputSchema") or t.get("input_schema") or t.get("parameters", {"type": "object", "properties": {}, "required": []}),
            }
            result.append(entry)
        return result

    def _build_tools_openai(self, tools: list) -> list:
        result = []
        for t in tools:
            entry = {
                "type": "function",
                "function": {
                    "name": t["name"],
                    "description": t.get("description", ""),
                    "parameters": t.get("inputSchema") or t.get("input_schema") or t.get("parameters", {"type": "object", "properties": {}, "required": []}),
                },
            }
            result.append(entry)
        return result

    async def tool_complete(self, messages: list, tools: list, max_tokens: int = 2048, timeout: int = 60) -> dict:
        if not tools:
            prompt = "\n".join(f"{m.get('role','')}: {m.get('content','')}" for m in messages)
            text = await self.complete(prompt=prompt, max_tokens=max_tokens, timeout=timeout)
            return {"role": "assistant", "content": text}

        last_response = None
        for ep in self.endpoints:
            try:
                sys_msg = None
                rest = []
                for m in messages:
                    if m.get("role") == "system":
                        sys_msg = m.get("content", "")
                    else:
                        rest.append(m)

                if ep["type"] == "anthropic":
                    anthropic_tools = self._build_tools_anthropic(tools)
                    anthropic_messages = self._to_anthropic_messages(rest)
                    payload = {
                        "model": self.model,
                        "max_tokens": max_tokens,
                        "stream": False,
                        "system": sys_msg or None,
                        "messages": anthropic_messages,
                        "tools": anthropic_tools,
                    }
                    headers = {
                        "x-api-key": ep["api_key"],
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json",
                    }
                elif ep["type"] == "openrouter":
                    model_for_endpoint = self.model
                    if self.model.startswith("claude-") and "/" not in self.model:
                        model_for_endpoint = f"anthropic/{self.model}"
                    openai_tools = self._build_tools_openai(tools)
                    payload = {
                        "model": model_for_endpoint,
                        "messages": messages,
                        "max_tokens": max_tokens,
                        "temperature": 0.2,
                        "stream": False,
                        "tools": openai_tools,
                        "tool_choice": "auto",
                    }
                    headers = {
                        "Authorization": f"Bearer {ep['api_key']}",
                        "Content-Type": "application/json",
                    }
                else:
                    openai_tools = self._build_tools_openai(tools)
                    payload = {
                        "model": self.model,
                        "messages": messages,
                        "max_tokens": max_tokens,
                        "temperature": 0.2,
                        "stream": False,
                        "tools": openai_tools,
                        "tool_choice": "auto",
                    }
                    headers = {
                        "Authorization": f"Bearer {ep['api_key']}",
                        "Content-Type": "application/json",
                    }

                async with httpx.AsyncClient() as client:
                    resp = await client.post(ep["url"], headers=headers, json=payload, timeout=timeout)
                    print(f"   tool_complete {ep['url']} -> HTTP {resp.status_code}")
                    if resp.status_code != 200:
                        print(f"   Resposta: {resp.text[:200]}")
                        continue
                    try:
                        data = resp.json()
                    except ValueError:
                        data = resp.text
                    result = self._parse_tool_response(data)
                    if result:
                        print(f"   tool_complete OK: {result.get('tool_calls',[])}")
                        return result
                    last_response = data
                    continue
            except Exception as e:
                print(f"   tool_complete {ep['url']} falhou: {type(e).__name__}: {e}")
                continue

        if last_response:
            text = _extract_text(last_response)
            if text:
                return {"role": "assistant", "content": text}

        # Fallback: modelo selecionado falhou em todos os endpoints.
        if self.model != settings.PRIMARY_LLM_MODEL:
            old = self.model
            self.model = settings.PRIMARY_LLM_MODEL
            print(f"tool_complete: modelo '{old}' falhou; tentando fallback primário '{self.model}'...")
            try:
                return await self.tool_complete(messages, tools, max_tokens=max_tokens, timeout=timeout)
            finally:
                self.model = old

        raise Exception("Todos os endpoints falharam para tool_complete.")

    def _to_anthropic_messages(self, messages: list) -> list:
        result = []
        for m in messages:
            role = m.get("role", "user")
            if role == "assistant":
                tool_calls = m.get("tool_calls") or []
                text = m.get("content") or ""
                blocks = []
                if text:
                    blocks.append({"type": "text", "text": text})
                for tc in tool_calls:
                    blocks.append({
                        "type": "tool_use",
                        "id": tc.get("id", ""),
                        "name": tc.get("name", ""),
                        "input": tc.get("input", tc.get("arguments", {})),
                    })
                if blocks:
                    result.append({"role": "assistant", "content": blocks})
            elif role == "tool":
                result.append({
                    "role": "user",
                    "content": [{
                        "type": "tool_result",
                        "tool_use_id": m.get("tool_call_id", ""),
                        "content": m.get("content", ""),
                    }],
                })
            elif role == "system":
                continue
            elif role == "user":
                content = m.get("content", "")
                if isinstance(content, list):
                    result.append({"role": "user", "content": content})
                elif content:
                    result.append({"role": "user", "content": content})
            else:
                content = m.get("content", "")
                if content:
                    result.append({"role": role, "content": content})

        # Mescla mensagens 'user' consecutivas (várias tool_result numa rodada)
        merged = []
        for msg in result:
            if msg["role"] == "user" and merged and merged[-1]["role"] == "user":
                prev = merged[-1]["content"]
                curr = msg["content"]
                if isinstance(prev, list) and isinstance(curr, list):
                    merged[-1] = {"role": "user", "content": prev + curr}
                else:
                    merged.append(msg)
            else:
                merged.append(msg)
        return merged

    def _parse_tool_response(self, data) -> dict | None:
        if isinstance(data, str):
            text = _parse_sse_text(data)
            if text:
                return {"role": "assistant", "content": text}
            return None
        if not isinstance(data, dict):
            return None

        # Anthropic: stop_reason == "tool_use"
        if data.get("stop_reason") == "tool_use":
            content = data.get("content", [])
            tool_calls = []
            text_parts = []
            for block in content if isinstance(content, list) else [content]:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    tool_calls.append({
                        "id": block.get("id", ""),
                        "name": block.get("name", ""),
                        "input": block.get("input", {}),
                    })
                elif isinstance(block, dict) and block.get("type") == "text":
                    text_parts.append(block.get("text", ""))
            if tool_calls:
                return {
                    "role": "assistant",
                    "content": "".join(text_parts) or None,
                    "tool_calls": tool_calls,
                }

        # OpenAI/OpenRouter: choices[0].message.tool_calls
        try:
            msg = data["choices"][0].get("message") or data["choices"][0]
            if isinstance(msg, dict) and msg.get("tool_calls"):
                oai_calls = msg["tool_calls"]
                if isinstance(oai_calls, list):
                    tool_calls = []
                    for tc in oai_calls:
                        func = tc.get("function", {})
                        tool_calls.append({
                            "id": tc.get("id", ""),
                            "name": func.get("name", ""),
                            "input": func.get("arguments", {}),
                        })
                        if isinstance(tool_calls[-1]["input"], str):
                            import json
                            try:
                                tool_calls[-1]["input"] = json.loads(tool_calls[-1]["input"])
                            except json.JSONDecodeError:
                                tool_calls[-1]["input"] = {"raw": tool_calls[-1]["input"]}
                    return {
                        "role": "assistant",
                        "content": msg.get("content"),
                        "tool_calls": tool_calls,
                    }
        except (KeyError, IndexError, TypeError):
            pass

        text = _extract_text(data)
        if text:
            return {"role": "assistant", "content": text}
        return None


class FallbackLLM:
    def __init__(self, fallback_models: list[dict], default_timeout: int = 20):
        self.models = fallback_models
        self.default_timeout = default_timeout

    async def complete(self, prompt: str, max_tokens: int = 300) -> str:
        last_exception = None
        for cfg in self.models:
            try:
                llm = LLM(model=cfg["model"])
                result = await llm.complete(prompt, max_tokens=max_tokens, timeout=self.default_timeout)
                print(f"    Fallback: {cfg['model']}")
                return result
            except Exception as e:
                print(f"    Fallback {cfg['model']} falhou: {type(e).__name__}")
                last_exception = e
                continue
        raise last_exception or Exception("Todos os modelos fallback falharam.")