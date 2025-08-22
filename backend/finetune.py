from transformers import GPT2LMHeadModel, GPT2Tokenizer, DataCollatorForLanguageModeling, Trainer, TrainingArguments
from datasets import load_dataset
import json

def fine_tune_model():
    dataset = load_dataset('json', data_files='../data/code_dataset.jsonl')
    tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
    tokenizer.pad_token = tokenizer.eos_token

    def preprocess(example):
        prompt = f"Code: {example['code']}\nLanguage: {example['language']}\nStatic Analysis: {json.dumps(example.get('static', {}))}\nAnalysis:"
        completion = json.dumps({"bugs": example['bugs'], "fixes": example['fixes'], "suggestions": example['suggestions']})
        tokens = tokenizer(prompt + completion + tokenizer.eos_token, truncation=True, padding='max_length', max_length=512)
        tokens["labels"] = tokens["input_ids"].copy()
        return tokens

    tokenized_dataset = dataset.map(preprocess, batched=False)
    data_collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)

    model = GPT2LMHeadModel.from_pretrained('gpt2')
    model.resize_token_embeddings(len(tokenizer))
    training_args = TrainingArguments(
        output_dir='./models',
        num_train_epochs=1,
        per_device_train_batch_size=2,
        save_steps=1000,
        save_total_limit=1,
        logging_steps=50,
        learning_rate=5e-5,
        report_to=[]
    )
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset['train'],
        data_collator=data_collator,
    )
    trainer.train()
    model.save_pretrained('./models/gpt2-finetuned')
    tokenizer.save_pretrained('./models/gpt2-finetuned')

if __name__ == '__main__':
    fine_tune_model()


