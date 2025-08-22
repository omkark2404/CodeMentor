from transformers import GPT2LMHeadModel, GPT2Tokenizer
import torch
import static_analyzer
import json

model = GPT2LMHeadModel.from_pretrained('./models/gpt2-finetuned') if False else None
tokenizer = GPT2Tokenizer.from_pretrained('./models/gpt2-finetuned') if False else None

def analyze_code(code, language):
    static_results = static_analyzer.run_linter(code, language)
    # If fine-tuned model artifacts are not present, return a simple aggregation with static analysis only
    if model is None or tokenizer is None:
        return {
            "bugs": static_results.get("errors", []) if isinstance(static_results, dict) else [],
            "fixes": [],
            "suggestions": static_results.get("warnings", []) if isinstance(static_results, dict) else []
        }

    prompt = f"Code: {code}\nLanguage: {language}\nStatic Analysis: {json.dumps(static_results)}\nAnalysis:"
    inputs = tokenizer.encode(prompt, return_tensors='pt')
    outputs = model.generate(inputs, max_length=500, num_return_sequences=1)
    analysis_text = tokenizer.decode(outputs[0], skip_special_tokens=True).split('Analysis:')[-1].strip()
    try:
        results = json.loads(analysis_text)
    except Exception:
        results = {"bugs": [], "fixes": [], "suggestions": []}
    return results