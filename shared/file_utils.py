from pathlib import Path

root_dir = Path(__file__).parent.parent

def read_prompts(prompt_name:str):
    prompt_path = f"{root_dir}/agents/prompts/{prompt_name}.txt"
    with open(prompt_path, "r") as f:
        return f.read()

def read_guardrails(prompt_name:str):
    prompt_path = f"{root_dir}/agents/guardrails/{prompt_name}.txt"
    with open(prompt_path, "r") as f:
        return f.read()

if __name__ == "__main__":
    print(read_prompts("parser_agent_prompt"))