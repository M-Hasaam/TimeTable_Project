Run backend:
cd AdminPanel/BackEnd
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app:app --reload --host 0.0.0.0 --port 8001

Run frontend:
cd AdminPanel/FrontEnd
python -m http.server 5500
open http://localhost:5500
