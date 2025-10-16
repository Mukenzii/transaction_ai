from pydantic import BaseModel, field_validator, Field,condecimal
from typing import Optional
from datetime import datetime


class TransactionBase(BaseModel):
    receiver_inn: str = Field(..., min_length=9, max_length=9)
    receiver_name: str = Field(..., min_length=1, max_length=255)
    receiver_hr: str = Field(..., min_length=20, max_length=30)
    amount: condecimal(gt=0, max_digits=18, decimal_places=2)
    bank_code: str = Field(..., min_length=5, max_length=8)
    tx_code: str = Field(..., min_length=3, max_length=50)

    description: Optional[str] = None



    @field_validator('receiver_inn')
    @classmethod
    def validate_inn(cls, v):
        if not v.isdigit():
            raise  ValueError('INN must be digits')
        return v


    @field_validator('receiver_hr')
    @classmethod
    def validate_receiver_hr(cls,v ):
        if not v.isdigit():
            raise ValueError("Reciever hr must be digits")
        return v

    @field_validator('bank_code')
    @classmethod
    def validate_bank_code(cls, v):
        if not v.isdigit():
            raise ValueError('Bank code must be digits')
        return v


class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)












