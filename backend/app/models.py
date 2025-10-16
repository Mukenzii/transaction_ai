from sqlalchemy import Column, Text,Integer, String, Numeric, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import  JSONB
from sqlalchemy.orm import Mapped, mapped_column

from decimal import Decimal
from datetime import datetime

import enum

Base = declarative_base()

class TransactionStatus(enum.Enum):
    draft = "draft"

    submitted = "submitted"

class Transaction(Base):

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    receiver_inn = Column(String(9), nullable=False, index=True)
    receiver_name = Column(String(255), nullable=False)
    receiver_hr = Column(String(20), nullable=False)
    bank_code = Column(String(7), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    tx_code = Column(String(50), nullable=False)
    description = Column(Text, nullable=True, server_default="")
    status = Column(String(20), nullable=False, server_default="submitted")

    created_at = Column(DateTime, default=datetime.utcnow,nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)



class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    tx_id = Column(Integer, nullable=True, index=True)
    action = Column(String(100), nullable=False)
    payload = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)





