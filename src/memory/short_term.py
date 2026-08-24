"""Buffer de conversa recente (últimas N mensagens)."""
from collections import deque


class ShortTermMemory:
    def __init__(self, max_turns: int = 10):
        self.buffer = deque(maxlen=max_turns * 2)  # user + assistant

    def add_user(self, msg: str):
        self.buffer.append(f"User: {msg}")

    def add_assistant(self, msg: str):
        self.buffer.append(f"Orion: {msg}")

    def get_context(self) -> str:
        return "\n".join(self.buffer)

    def clear(self):
        self.buffer.clear()