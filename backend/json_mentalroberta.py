from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from dotenv import load_dotenv
load_dotenv()
import os

HF_TOKEN = os.getenv("HF_TOKEN")

MODEL_NAME = "mental/mental-roberta-base"

from huggingface_hub import login

login(HF_TOKEN)

# tokenizer + model
# tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, token=HF_TOKEN)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, token=HF_TOKEN)

def analyze_text(text: str):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)

    with torch.no_grad():
        outputs = model(**inputs)

    logits = outputs.logits
    probs = torch.softmax(logits, dim=1)[0]

    labels = model.config.id2label

    results = {
        labels[i]: float(probs[i])
        for i in range(len(probs))
    }

    return dict(sorted(results.items(), key=lambda x: x[1], reverse=True))


# --- test ---
text = "I can't sleep, I feel overwhelmed and anxious all the time."

result = analyze_text(text)

print("RESULT:")
for k, v in result.items():
    print(f"{k}: {v:.3f}")