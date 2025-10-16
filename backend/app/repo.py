from sqlalchemy.orm import Session

from sqlalchemy import desc


from typing import List, Optional
from .models import Transaction, AuditLog, TransactionStatus
from .schemas import TransactionCreate

class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db


    def create(self, transaction_data: TransactionCreate):

        transaction = Transaction(**transaction_data.model_dump())

        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)

        return transaction

    def get_by_id(self, tx_id):
        return self.db.query(Transaction).filter(Transaction.id == tx_id).first()

    def get_all(self,
                status: Optional = None,
                inn: Optional = None,
                limit: int = 20):

        query = self.db.query(Transaction)

        if status:
            query = query.filter(Transaction.status == status)

        if inn:
            query = query.filter(Transaction.receiver_inn == inn)

        return query.order_by(desc(Transaction.created_at)).limit(limit).all()

    def change_status(self, tx_id, new_status):
        transaction = self.get_by_id(tx_id)
        if transaction:
            if hasattr(new_status, "value"):
                new_status = new_status.value
            transaction.status = str(new_status)
            self.db.commit()
            self.db.refresh(transaction)
        return transaction

class AuditLogRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, tx_id: Optional, action: str, payload: dict = None):
        log = AuditLog(tx_id=tx_id, action=action, payload=payload or {})

        self.db.add(log)

        self.db.commit()
        self.db.refresh(log)

        return log








