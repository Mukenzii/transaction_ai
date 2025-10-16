from pathlib import Path
import json, re, torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL_PATH = Path(__file__).parent / "models" / "minilm-intent-trained"
_tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, local_files_only=True)
_model = AutoModelForCausalLM.from_pretrained(MODEL_PATH, local_files_only=True, dtype=torch.float32)
_model.eval()
if _tokenizer.pad_token is None:
    _tokenizer.pad_token = _tokenizer.eos_token


def _gen(prompt: str, max_new_tokens: int = 128) -> str:
    x = _tokenizer(prompt, return_tensors="pt")
    with torch.no_grad():
        y = _model.generate(**x, max_new_tokens=max_new_tokens)
    return _tokenizer.decode(y[0], skip_special_tokens=True)


def _normalize_amount(amount_str: str) -> str:
    s = re.sub(r"[^\d.,]", "", amount_str)
    s = s.replace(",", "").replace(".", "")
    return s.strip()


def extract_slots(message: str) -> dict:
    text = message.lower().strip()

    patterns = {
        "receiver_inn": r"(?:inn|инн|stir|стир)\D*(\d{9})",
        "receiver_hr": r"(?:hisob\s*raqami|счет|h/?r|account)\D*(20\d{18})",
        "bank_code": r"(?:bank\s*(?:code|kodi|коди|код)?)[^\d]*(\d{5})",
        "amount": (
            r"(?:на\s*)?([\d\s.,]+)\s*(?:"
            r"so['‘`]?m|"
            r"сум(?:м|м[аы])?|"
            r"summa|sum|uzs|usd|eur|"
            r"доллар(?:ов|а)?|евро|"
            r"сом|сўм|soum"
            r")"
        ),
        "tx_code": r"(?:kod|код|code|tx[\s_-]?code|ord[\s_-]?|inv[\s_-]?)[^\w]*([A-ZА-Я]{2,5}-?\d+)",
        "description": r"(?:izoh|описание|desc|description)\s*[:\-– ]*\s*(.+)$",
    }

    data = {k: "" for k in patterns.keys()}

    for key, pattern in patterns.items():
        m = re.search(pattern, text, flags=re.I)
        if not m:
            continue
        val = m.group(1).strip()
        if key == "amount":
            val = _normalize_amount(val)
        data[key] = val

    if not data["receiver_inn"]:
        m = re.search(r"\b\d{9}\b", text)
        if m:
            data["receiver_inn"] = m.group(0)

    if not data["receiver_hr"]:
        m = re.search(r"\b20\d{18}\b", text)
        if m:
            data["receiver_hr"] = m.group(0)

    if not data["bank_code"]:
        m = re.search(r"\b\d{5}\b", text)
        if m:
            data["bank_code"] = m.group(0)

    if not data["tx_code"]:
        m = re.search(r"\b[A-ZА-Я]{2,5}-?\d+\b", text)
        if m:
            data["tx_code"] = m.group(0).upper()

    if data["description"]:
        data["description"] = re.sub(r'[“”"»«]', "", data["description"]).strip(" .")

    return data
