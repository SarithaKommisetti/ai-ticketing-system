from fastapi import FastAPI, Depends, Form
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
import models
from database import SessionLocal, engine
from ai_service import analyze_ticket
from routing import assign_employee

# Create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()


# ---------------- DB CONNECTION ----------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------- HOME PAGE ----------------
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <head>
        <title>AI Ticketing System</title>
        <style>
            body {
                font-family: Arial;
                background: #f4f6f8;
                padding: 40px;
            }
            .container {
                max-width: 600px;
                margin: auto;
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 10px rgba(0,0,0,0.1);
            }
            h1 {
                text-align: center;
                color: #333;
            }
            input, textarea {
                width: 100%;
                padding: 10px;
                margin-top: 10px;
                border-radius: 5px;
                border: 1px solid #ccc;
            }
            button {
                margin-top: 15px;
                width: 100%;
                padding: 12px;
                background: #007bff;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                cursor: pointer;
            }
            button:hover {
                background: #0056b3;
            }
            .links {
                text-align: center;
                margin-top: 20px;
            }
            a {
                text-decoration: none;
                color: #007bff;
                margin: 0 10px;
            }
        </style>
    </head>

    <body>
        <div class="container">
            <h1>🚀 AI Ticketing System</h1>

            <form action="/tickets/" method="post">
                <input name="title" placeholder="Enter Title" required>
                <textarea name="description" placeholder="Describe your issue..." required></textarea>
                <button type="submit">Submit Ticket</button>
            </form>

            <div class="links">
                <a href="/tickets/view">📋 View Tickets</a> |
                <a href="/docs">⚙ API Docs</a>
            </div>
        </div>
    </body>
    </html>
    """
# ---------------- CREATE TICKET ----------------
@app.post("/tickets/")
def create_ticket(
    title: str = Form(...),
    description: str = Form(...),
    db: Session = Depends(get_db)
):
    ai_result = analyze_ticket(description)

    assigned_to = None

    if ai_result["resolution_path"] != "Auto-resolve":
        assigned_to = assign_employee(
            db,
            ai_result["department"],
            description
        )

    new_ticket = models.Ticket(
        title=title,
        description=description,
        category=ai_result["category"],
        severity=ai_result["severity"],
        department=ai_result["department"],
        assigned_to=assigned_to,
        sentiment=ai_result["sentiment"],
        ai_summary=ai_result["summary"],
        confidence_score=ai_result["confidence_score"],
        estimated_time=ai_result["estimated_time"],
        status="Resolved" if ai_result["resolution_path"] == "Auto-resolve" else "Assigned"
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return {
        "message": "✅ Ticket Created",
        "ticket_id": new_ticket.id
    }


# ---------------- VIEW TICKETS (UI) ----------------
@app.get("/tickets/view", response_class=HTMLResponse)
def view_tickets(db: Session = Depends(get_db)):
    tickets = db.query(models.Ticket).all()

    html = """
    <html>
    <head>
        <style>
            body {
                font-family: Arial;
                background: #f4f6f8;
                padding: 40px;
            }
            .ticket {
                background: white;
                padding: 15px;
                margin-bottom: 15px;
                border-radius: 8px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }
            h1 {
                text-align: center;
            }
            .back {
                display: block;
                margin-bottom: 20px;
                text-decoration: none;
                color: blue;
            }
        </style>
    </head>
    <body>

    <h1>📋 All Tickets</h1>
    <a class="back" href="/">⬅ Back</a>
    """

    for t in tickets:
        html += f"""
        <div class="ticket">
            <h3>{t.title}</h3>
            <p><b>Category:</b> {t.category}</p>
            <p><b>Severity:</b> {t.severity}</p>
            <p><b>Department:</b> {t.department}</p>
            <p><b>Assigned To:</b> {t.assigned_to}</p>
            <p><b>Status:</b> {t.status}</p>
        </div>
        """

    html += "</body></html>"
    return html

# ---------------- GET TICKETS (API) ----------------
@app.get("/tickets/")
def get_tickets(db: Session = Depends(get_db)):
    return db.query(models.Ticket).all()


# ---------------- GET EMPLOYEES (API) ----------------
@app.get("/employees/")
def get_employees(db: Session = Depends(get_db)):
    return db.query(models.Employee).all()