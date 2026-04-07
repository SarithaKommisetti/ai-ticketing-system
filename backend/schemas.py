from pydantic import BaseModel

class TicketCreate(BaseModel):
    title: str
    description: str


class TicketResponse(BaseModel):
    id: int
    category: str
    severity: str
    status: str
    department: str
    assigned_to: str

    class Config:
        from_attributes = True
