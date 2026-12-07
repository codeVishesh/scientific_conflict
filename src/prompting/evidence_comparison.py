from .prompt_manager import build_prompt

def make_prompt(pair, text_a: str, text_b: str) -> str:
    return build_prompt(pair, text_a, text_b, "comparative")
