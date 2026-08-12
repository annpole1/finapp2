from datetime import datetime, date

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from .database import Base

CATEGORIES = ["покупки", "аптеки", "коммунальные", "еда", "транспорт", "развлечения", "прочее"]


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    transactions = relationship("Transaction", back_populates="owner", cascade="all, delete-orphan")
    budgets = relationship("Budget", back_populates="owner", cascade="all, delete-orphan")
    receipts = relationship("Receipt", back_populates="owner", cascade="all, delete-orphan")


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (UniqueConstraint("id", "user_id", name="uq_tx_user"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    kind = Column(String, nullable=False, default="expense")  # income | expense
    category = Column(String, nullable=False, default="прочее", index=True)
    amount = Column(Float, nullable=False)
    date = Column(Date, default=date.today, nullable=False, index=True)
    description = Column(String, default="")
    receipt_id = Column(Integer, ForeignKey("receipts.id"), nullable=True)

    owner = relationship("User", back_populates="transactions")


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    period = Column(String, nullable=False, default="month")  # day | week | month
    category = Column(String, nullable=True, default=None)  # None = общий бюджет
    limit_amount = Column(Float, nullable=False)

    owner = relationship("User", back_populates="budgets")


class Receipt(Base):
    __tablename__ = "receipts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    image_path = Column(String, nullable=False)
    ocr_text = Column(String, default="")
    created_at = Column(DateTime, server_default=func.now())

    owner = relationship("User", back_populates="receipts")
