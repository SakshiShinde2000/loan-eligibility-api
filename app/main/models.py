from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class LoanApplication(Base):
    __tablename__ = 'loan_applications'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(Integer)
    income = Column(Integer)
    loan_amount = Column(Integer)
    eligible = Column(Boolean)
    approved_amount = Column(Integer)
    decision = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
