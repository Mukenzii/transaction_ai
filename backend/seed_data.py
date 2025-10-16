from app.database import SessionLocal
from app.models import Transaction

def seed_data():
    db = SessionLocal()
    if db.query(Transaction).count() == 0:
        demo_tx = Transaction(
            receiver_inn="305123456",
            receiver_hr="20208000105290030031",
            bank_code="01145",
            amount=3500000,
            tx_code="INV-22",
            description="Seed payment",
            status="Submitted"
        )
        db.add(demo_tx)
        db.commit()
        print("Seed inserted")
    else:
        print("Data already exists")
    db.close()

if __name__ == "__main__":
    seed_data()
