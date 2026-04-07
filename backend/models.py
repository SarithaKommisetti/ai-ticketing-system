from sqlalchemy import Column, Integer, String, Float, Text
from database import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(Text)
    category = Column(String)
    severity = Column(String)
    status = Column(String, default="New")
    department = Column(String)
    assigned_to = Column(String)
    sentiment = Column(String)
    ai_summary = Column(Text)
    confidence_score = Column(Float)
    estimated_time = Column(String)


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String)
    department = Column(String)
    role = Column(String)
    skills = Column(String)
    availability = Column(String)
    current_load = Column(Integer, default=0)
    avg_resolution_time = Column(Float, default=1.0)
