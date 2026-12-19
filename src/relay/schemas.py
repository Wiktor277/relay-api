from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, field_validator
from datetime import datetime



OrderStatus = Literal["pending", "confirmed", "shipped", "delivered", "cancelled"]
class OrderItemCreate(BaseModel):
    sku: str 
    quantity: int = Field(gt=0)
    unit_price: Decimal = Field(gt=0)

    @field_validator("sku")
    @classmethod
    def clean_sku(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if len(cleaned) < 3:
            raise ValueError("SKU must have at least 3 characters")
        return cleaned

class OrderCreate(BaseModel):
    customer_email: str
    items: list[OrderItemCreate] = Field(min_length=1)
    customer_notes: str | None = Field(default=None, max_length=500)

    @field_validator("customer_email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        parts = cleaned.split("@")
        if len(parts) != 2 or not parts[0] or "." not in parts[1]:
            raise ValueError("Invalid email address")
        return cleaned


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


class OrderResponse(BaseModel):
    id: str
    customer_email: str
    status: OrderStatus
    items: list[OrderItemCreate]
    customer_notes: str | None
    total_amount: Decimal
    created_at: datetime
