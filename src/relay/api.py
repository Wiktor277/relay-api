from datetime import datetime,timezone
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from relay.schemas import OrderCreate, OrderResponse, OrderStatus, OrderStatusUpdate
from decimal import Decimal



ORDERS_DB: dict[str, dict] = {}

ALLOWED_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] ={
    "pending": {"confirmed", "cancelled"},
    "confirmed": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "cancelled": set(),
    "delivered": set(),
}


app = FastAPI()

@app.get("/")
def home():
    return {"message": "Relay API działa"}

@app.post("/orders", status_code=201, response_model=OrderResponse)
def create_order(payload: OrderCreate) -> dict:
    order_id = f"ORD-{uuid4().hex[:6].upper()}"
    while order_id in ORDERS_DB:
        order_id = f"ORD-{uuid4().hex[:6].upper()}"
    total_amount = sum(
        (item.quantity * item.unit_price for item in payload.items),
        Decimal("0.00"),
    )

    order_record = {
        **payload.model_dump(),  
        "id": order_id,
        "status": "pending",
        "total_amount": total_amount,
        "created_at": datetime.now(timezone.utc),
        "internal_notes": "Standard verification pending",
    }

    ORDERS_DB[order_id] = order_record
    return order_record

@app.get("/orders", response_model=list[OrderResponse])
def list_orders(status: OrderStatus | None = None) -> list[dict]:
    orders = list(ORDERS_DB.values())

    if status is not None:
        return [order for order in orders if order["status"] == status]

    return orders

@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: str) -> dict:
    if order_id not in ORDERS_DB:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return ORDERS_DB[order_id]

@app.patch("/orders/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: str, payload: OrderStatusUpdate) -> dict:
    if order_id not in ORDERS_DB:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    order = ORDERS_DB[order_id]
    current_status: OrderStatus = order["status"]

    if payload.status not in ALLOWED_TRANSITIONS[current_status]:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Cannot transition order {order_id} "
                    f"from '{current_status}' to '{payload.status}'"
                ),
            )

    order["status"] = payload.status
    return order