from transformers import GPT2LMHeadModel, GPT2Tokenizer
import torch
import static_analyzer
import json
import logging
import os

logger = logging.getLogger(__name__)

MODEL_PATH = './models/gpt2-finetuned'
model = None
tokenizer = None
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


def load_model() -> bool:
    """Attempt to load fine-tuned model, fallback to base GPT-2 if not found."""
    global model, tokenizer
    try:
        if os.path.exists(MODEL_PATH):
            logger.info(f"Loading fine-tuned GPT-2 from {MODEL_PATH}")
            model = GPT2LMHeadModel.from_pretrained(MODEL_PATH)
            tokenizer = GPT2Tokenizer.from_pretrained(MODEL_PATH)
        else:
            logger.warning(f"Fine-tuned model not found at {MODEL_PATH}. Falling back to base 'gpt2'.")
            model = GPT2LMHeadModel.from_pretrained('gpt2')
            tokenizer = GPT2Tokenizer.from_pretrained('gpt2')

        # Ensure pad token exists
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        model.to(device)
        model.eval()
        logger.info(f"GPT-2 loaded on {device}")
        return True
    except Exception as e:
        logger.error(f"Failed to load GPT-2 model: {e}")
        model = None
        tokenizer = None
        return False


MODEL_LOADED = load_model()


def _static_only_response(static_results):
    """Map static analyzer results into unified response format."""
    bugs, fixes, suggestions = [], [], []
    if isinstance(static_results, dict):
        for i, err in enumerate(static_results.get('errors', []) or []):
            if isinstance(err, str):
                bugs.append({
                    'id': f'bug_{i}',
                    'line': None,
                    'message': err,
                    'severity': 'error',
                    'type': 'static'
                })
        for i, warn in enumerate(static_results.get('warnings', []) or []):
            if isinstance(warn, str):
                suggestions.append({
                    'id': f'suggestion_{i}',
                    'message': warn,
                    'improvement': 'Consider addressing this warning',
                    'category': 'static'
                })
    return {
        'bugs': bugs,
        'fixes': fixes,
        'suggestions': suggestions
    }


def analyze_code(code: str, language: str) -> dict:
    """Analyze code using static analyzer and GPT-2 (when available)."""
    static_results = static_analyzer.run_linter(code, language)

    if not MODEL_LOADED or model is None or tokenizer is None:
        logger.warning('Model unavailable. Returning static analysis only.')
        return _static_only_response(static_results)

    prompt = (
        f"Analyze this {language} code for bugs, fixes, and suggestions.\n\n"
        f"Code:\n{code}\n\n"
        f"Static Analysis Results: {json.dumps(static_results)}\n\n"
        "Provide a strict JSON object with keys 'bugs', 'fixes', 'suggestions'."
    )

    try:
        inputs = tokenizer(
            prompt,
            return_tensors='pt',
            truncation=True,
            max_length=512
        ).to(device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=min(768, inputs['input_ids'].shape[1] + 200),
                temperature=0.7,
                top_k=50,
                top_p=0.9,
                do_sample=True,
                num_return_sequences=1,
                pad_token_id=tokenizer.eos_token_id,
                early_stopping=True
            )

        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Heuristic to find JSON
        start = generated_text.find('{')
        end = generated_text.rfind('}')
        if start != -1 and end != -1 and end > start:
            json_str = generated_text[start:end + 1]
            try:
                ai_results = json.loads(json_str)
                # Merge static + AI
                base = _static_only_response(static_results)
                return {
                    'bugs': (base.get('bugs') or []) + (ai_results.get('bugs') or []),
                    'fixes': ai_results.get('fixes') or [],
                    'suggestions': (base.get('suggestions') or []) + (ai_results.get('suggestions') or []),
                }
            except json.JSONDecodeError:
                logger.error('Generated output was not valid JSON. Returning static analysis only.')
    except Exception as e:
        logger.error(f'GPT-2 inference error: {e}')

    # Fallback
    return _static_only_response(static_results)


def check_model_status() -> dict:
    """Health check for model availability."""
    status = {
        'model_loaded': bool(MODEL_LOADED and model is not None and tokenizer is not None),
        'model_path': MODEL_PATH,
        'device': str(device),
        'model_exists': model is not None,
        'tokenizer_exists': tokenizer is not None,
    }
    return status


def get_model_metrics():
    """Mock metrics for dashboard (replace with real evaluation in prod)."""
    try:
        return {
            'precision': 0.85,
            'recall': 0.78,
            'f1_score': 0.81,
            'accuracy': 0.83,
            'model_version': '1.0.0',
            'last_updated': '2024-01-15T10:30:00Z',
            'supported_languages': ['c', 'cpp', 'csharp', 'python', 'java', 'javascript', 'r', 'rust'],
            'total_analyses': 15420,
            'avg_processing_time_ms': 245,
        }
    except Exception as e:
        return {'error': str(e), 'status': 'unavailable'}