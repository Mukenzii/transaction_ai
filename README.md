# Bank Transaction NLP System

Multilingual bank transaction management with BERT intent classification and real-time chat.

## Requirements

- Docker & Docker Compose
- Python 3.11+
- Node.js 18+

## Download project

### 1. Clone
```bash
https://github.com/Mukenzii/transaction_ai
cd transaction_ai
```

### 2. Download models
```bash
You can download models from here: https://www.dropbox.com/t/30EMDxJ6tyWxKtGV

Path needs to be /backend/app/nlp/models

```

### 3. Configure Environment 

Create `backend/.env`:
```bash
DATABASE_URL=postgresql://postgres:123456@db:5432/bank_transactions
NLP_MODEL_PATH=./app/nlp/models/minilm-intent-trained
```

### 4. Run Everything
```bash
docker-compose up --build
```

### 5. Migrations with database

Create migration

```bash
docker-compose exec backend alembic revision --autogenerate -m "Initial schema"
```

Apply it

```bash
docker-compose exec backend alembic upgrade head
```



That's it! Services will start automatically.

### 6. Access

- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:5173
- Database: localhost:5432

## Test It

Option-1

You can test using with UI page

Option-2

Open browser console at http://localhost:8000/docs:
```javascript
const ws = new WebSocket("ws://localhost:8000/ws/chat");
ws.onopen = () => {
    ws.send(JSON.stringify({
        message: "20208000105290030001 ga 1000000 so'm, INN 305123456, bank 01145, kod TEST-001"
    }));
};
ws.onmessage = (e) => console.log(JSON.parse(e.data));
```

### Example Prompts

**Uzbek:**
```
20208000105290030001 ga 12 500 000 so'm o'tkaz, INN 305123456, bank 01145, kod ORD-778, izoh: test
```

**Russian:**
```
Список транзакций
```

**English:**
```
Send transaction 1
```

## Local Development (Without Docker)

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
alembic upgrade head
python seed_data.py
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
