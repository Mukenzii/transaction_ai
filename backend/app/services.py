from sqlalchemy.orm import Session
from typing import Dict, List, Tuple, Optional
from .repo import TransactionRepository, AuditLogRepository
from .schemas import TransactionCreate, TransactionResponse
from .models import TransactionStatus


class TransactionService:
    def __init__(self, db: Session):
        self.db = db
        self.tx_repo = TransactionRepository(db)
        self.audit_repo = AuditLogRepository(db)

    def create_transaction(self, slots: Dict) -> Tuple[Optional[TransactionResponse], List[str]]:
        required = ['receiver_inn', 'receiver_hr', 'bank_code', 'amount', 'tx_code']
        missing = [f for f in required if f not in slots or not slots[f]]

        if missing:
            return None, missing

        if 'receiver_name' not in slots:
            slots['receiver_name'] = 'Unknown'

        try:
            tx_data = TransactionCreate(**slots)

            transaction = self.tx_repo.create(tx_data)

            self.audit_repo.create(transaction.id, "create", slots)

            return TransactionResponse.model_validate(transaction), []

        except Exception as e:
            self.db.rollback()
            raise

    def get_transactions(
            self,
            status: Optional[str] = None,
            inn: Optional[str] = None,
            limit: int = 20
    ) -> List[TransactionResponse]:
        transactions = self.tx_repo.get_all(status=status, inn=inn, limit=limit)
        return [TransactionResponse.model_validate(tx) for tx in transactions]

    def send_transaction(self, tx_id: int) -> Optional[TransactionResponse]:
        transaction = self.tx_repo.change_status(tx_id, TransactionStatus.submitted)

        if transaction:
            transaction = self.tx_repo.change_status(tx_id, TransactionStatus.submitted)
            return TransactionResponse.model_validate(transaction)

        return None

    def get_transaction_by_id(self, tx_id: int) -> Optional[TransactionResponse]:
        transaction = self.tx_repo.get_by_id(tx_id)
        if transaction:
            return TransactionResponse.model_validate(transaction)
        return None