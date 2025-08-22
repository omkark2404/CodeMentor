import json
import random
import os

languages = ["c", "cpp", "csharp", "python", "java", "javascript", "r", "rust"]

templates = {
    "javascript": [
        {"buggy": "var x = 1;", "bugs": ["use const"], "fixes": ["const x = 1;"], "suggestions": ["use let if reassign"]}
    ],
    "python": [
        {"buggy": "def add(a, b): return a + b", "bugs": ["no types"], "fixes": ["def add(a: int, b: int) -> int: return a + b"], "suggestions": ["add docstring"]}
    ],
}

def generate_snippet(language):
    base = random.choice(templates.get(language, templates.get('python')))
    return {
        "code": base["buggy"],
        "bugs": base["bugs"],
        "fixes": base["fixes"],
        "suggestions": base["suggestions"],
        "language": language,
        "static": {"errors": random.choice(["no error", "syntax error"])}
    }

def generate_dataset():
    os.makedirs('../data', exist_ok=True)
    with open('../data/code_dataset.jsonl', 'w', encoding='utf-8') as f:
        for lang in languages:
            for _ in range(200):
                snippet = generate_snippet(lang)
                f.write(json.dumps(snippet) + '\n')

if __name__ == '__main__':
    generate_dataset()


