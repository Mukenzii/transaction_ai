from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_PATH = Path(__file__).parent / "models" / "minilm-intent-trained"

_tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True)
_model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH, local_files_only=True)
_model.eval()

INTENT_LABELS = ["create_transaction", "help"]


def detect_intent(message: str) -> str:
    batch = _tokenizer(message, return_tensors="pt", truncation=True, padding=True)
    with torch.no_grad():
        logits = _model(**batch).logits
        probs = torch.softmax(logits, dim=1)
        idx = int(torch.argmax(probs))
    intent = INTENT_LABELS[idx]
    print(f"🧩 Intent: {intent}")
    return intent
