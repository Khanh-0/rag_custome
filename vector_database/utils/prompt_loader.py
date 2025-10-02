# vector_database/utils/prompt_loader.py
from pathlib import Path

PROMPT_DIR = Path("src/backend/utils/app/prompts")

def load_prompt(name: str) -> str:
    """Load prompt file theo tên (không cần đuôi .txt)"""
    path = PROMPT_DIR / f"{name}.txt"
    return path.read_text(encoding="utf-8")

def build_chat_prompt(context: str, question: str) -> str:
    """Ghép chat prompt với context + question"""
    template = load_prompt("chat_prompt")
    return template.replace("{context}", context).replace("{question}", question)

def load_system_prompt() -> str:
    """Load system prompt"""
    return load_prompt("system_prompt")
