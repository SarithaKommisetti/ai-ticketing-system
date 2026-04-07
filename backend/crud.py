from models import Ticket

def create_ticket(db, data):
    ticket = Ticket(**data)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket
