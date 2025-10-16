from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import re
import json
from decimal import Decimal

from .database import get_db
from .schemas import TransactionResponse, TransactionCreate
from .services import TransactionService
from .nlp.slots import extract_slots
from .nlp.intent import detect_intent

app = FastAPI(title="Bank Transaction NLP API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

intent_classifier = None
slot_extractor = None


async def safe_send_json(ws: WebSocket, data: dict):
    await ws.send_text(json.dumps(data, default=lambda o: float(o) if isinstance(o, Decimal) else o))


# def make_json_serializable(obj):
#     if isinstance(obj, Decimal):
#         return float(obj)
#     elif isinstance(obj, dict):
#         return {k: make_json_serializable(v) for k, v in obj.items()}
#     elif isinstance(obj, (list, tuple)):
#         return [make_json_serializable(item) for item in obj]
#     return obj


@app.get("/")
def root():
    return {"message": "Bank Transaction NLP API"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "nlp_loaded": intent_classifier is not None
    }


@app.get("/api/transactions", response_model=List[TransactionResponse])
def get_transactions(
        status: Optional[str] = None,
        inn: Optional[str] = None,
        limit: int = 20,
        db: Session = Depends(get_db)
):
    service = TransactionService(db)
    return service.get_transactions(status=status, inn=inn, limit=limit)


@app.post("/api/transactions", response_model=TransactionResponse)
def create_transaction(
        transaction: TransactionCreate,
        db: Session = Depends(get_db)
):
    service = TransactionService(db)
    slots = transaction.model_dump()

    result, missing = service.create_transaction(slots)

    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required fields: {', '.join(missing)}"
        )

    return result


@app.get("/api/transactions/{tx_id}", response_model=TransactionResponse)
def get_transaction(tx_id: int, db: Session = Depends(get_db)):
    service = TransactionService(db)
    result = service.get_transaction_by_id(tx_id)

    if not result:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return result


@app.post("/api/transactions/{tx_id}/send", response_model=TransactionResponse)
def send_transaction(tx_id: int, db: Session = Depends(get_db)):
    service = TransactionService(db)
    result = service.send_transaction(tx_id)
    return result


@app.websocket("/ws/chat")
async def chat(ws: WebSocket, db: Session = Depends(get_db)):
    await ws.accept()
    service = TransactionService(db)

    try:
        while True:
            msg = await ws.receive_text()
            intent = detect_intent(msg)

            if intent == "create_transaction":
                slots = extract_slots(msg)
                result, missing = service.create_transaction(slots)

                if missing:
                    await ws.send_json({
                        "type": "bot",
                        "intent": "create_transaction",
                        "text": f"Please provide missing fields: {', '.join(missing)}",
                        "slots": slots
                    })
                else:
                    await ws.send_json({
                        "type": "system",
                        "event": "transaction_saved",
                        "tx_id": result.id,
                        "intent": "create_transaction",
                        "slots": slots
                    })

                    confirmation_text = (
                        f"Transaction #{result.id} successfully created!\n"
                        f"Amount: {float(result.amount):,.2f}\n"
                        f"INN: {result.receiver_inn}\n"
                        f"Bank code: {result.bank_code}\n"
                        f"Status: {result.status}"
                    )
                    await ws.send_json({
                        "type": "bot",
                        "text": confirmation_text
                    })

            else:
                await ws.send_json({
                    "type": "bot",
                    "intent": "help",
                    "text": "I can create a transaction from your message."
                })

    except WebSocketDisconnect:
        print("Client disconnected.")




async def handle_create_transaction(websocket, service, slots):
    if 'receiver_name' not in slots or not slots['receiver_name']:
        slots['receiver_name'] = 'Unknown'

    result, missing = service.create_transaction(slots)

    if missing:
        field_names = {
            'receiver_inn': 'Receiver INN / Qabul qiluvchi INN / ИНН получателя',
            'receiver_name': 'Company name / Korxona nomi / Название компании',
            'receiver_hr': 'Account number / Hisob raqami / Расчетный счет',
            'bank_code': 'Bank code / Bank kodi / Код банка',
            'amount': 'Amount / Summa / Сумма',
            'tx_code': 'Transaction code / Kod / Код',
            'description': 'Description / Izoh / Описание'
        }

        missing_field = missing[0]
        await websocket.send_json({
            "type": "bot",
            "text": f"Please provide: {field_names.get(missing_field, missing_field)}",
            "intent": "create_transaction",
            "slots": slots,
            "pending_fields": missing
        })
    else:
        await websocket.send_json({
            "type": "system",
            "event": "transaction_saved",
            "tx_id": result.id,
            "text": f"Transaction #{result.id} created successfully in DRAFT status!",
            "transaction": {
                "id": result.id,
                "receiver_inn": result.receiver_inn,
                "receiver_name": result.receiver_name,
                "amount": float(result.amount),
                "status": result.status
            }
        })

        confirmation_text = (f"Transaction #{result.id} created successfully!\n\n")

        await websocket.send_json({
            "type": "bot",
            "text": confirmation_text
        })


async def handle_list_transactions(websocket, service):
    transactions = service.get_transactions(limit=10)

    await websocket.send_json({
        "type": "bot",
        "text": f"Found {len(transactions)} recent transactions",
        "intent": "list_transactions",
        "data": [
            {
                "id": tx.id,
                "receiver_name": tx.receiver_name,
                "receiver_inn": tx.receiver_inn,
                "amount": float(tx.amount),
                "status": tx.status,
                "tx_code": tx.tx_code
            }
            for tx in transactions
        ]
    })


async def handle_send_transaction(websocket, service, message):
    tx_id_match = re.search(r'\d+', message)

    if not tx_id_match:
        await websocket.send_json({
            "type": "error",
            "text": "Please specify transaction ID"
        })
        return

    tx_id = int(tx_id_match.group())
    result = service.send_transaction(tx_id)

    if result:
        await websocket.send_json({
            "type": "system",
            "event": "transaction_sent",
            "tx_id": tx_id,
            "text": f"Transaction #{tx_id} has been submitted successfully!",
            "transaction": {
                "id": result.id,
                "status": result.status
            }
        })
    else:
        await websocket.send_json({
            "type": "error",
            "text": f"Transaction #{tx_id} not found or already submitted"
        })
