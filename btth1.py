from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

carriers = [
    {
        "id": 1,
        "code": "GHN",
        "name": "Giao Hang Nhanh",
        "max_weight_capacity": 5000,
        "status": "ACTIVE",
    },
    {
        "id": 2,
        "code": "GHTK",
        "name": "Giao Hang Tiet Kiem",
        "max_weight_capacity": 3000,
        "status": "ACTIVE",
    },
]

shipments = []


class Carrier(BaseModel):
    code: str
    name: str = Field(..., min_length=3)
    max_weight_capacity: int = Field(..., gt=0)
    status: str


class Shipment(BaseModel):
    carrier_id: int
    order_reference: str
    total_weight: int = Field(..., gt=0)
    dispatch_date: str
    shift: str


# ---------------- CARRIERS ----------------


@app.post("/carriers", status_code=status.HTTP_201_CREATED)
def create_carrier(carrier: Carrier):
    if any(c["code"] == carrier.code for c in carriers):
        raise HTTPException(400, "Carrier code already exists")

    if carrier.status not in ["ACTIVE", "INACTIVE", "SUSPENDED"]:
        raise HTTPException(400, "Invalid status")

    new = {"id": len(carriers) + 1, **carrier.model_dump()}
    carriers.append(new)
    return new


@app.get("/carriers")
def get_carriers(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    min_weight: Optional[int] = None,
):
    result = carriers

    if keyword:
        result = [
            c
            for c in result
            if keyword.lower() in c["code"].lower()
            or keyword.lower() in c["name"].lower()
        ]

    if status:
        result = [c for c in result if c["status"] == status]

    if min_weight:
        result = [c for c in result if c["max_weight_capacity"] >= min_weight]

    return result


@app.get("/carriers/{carrier_id}")
def get_carrier(carrier_id: int):
    for c in carriers:
        if c["id"] == carrier_id:
            return c
    raise HTTPException(404, "Carrier not found")


@app.put("/carriers/{carrier_id}")
def update_carrier(carrier_id: int, carrier: Carrier):
    for c in carriers:
        if c["id"] == carrier_id:
            c.update(carrier.model_dump())
            return c
    raise HTTPException(404, "Carrier not found")


@app.delete("/carriers/{carrier_id}")
def delete_carrier(carrier_id: int):
    for c in carriers:
        if c["id"] == carrier_id:
            carriers.remove(c)
            return {"message": "Deleted"}
    raise HTTPException(404, "Carrier not found")


# ---------------- SHIPMENTS ----------------


@app.post("/shipments", status_code=status.HTTP_201_CREATED)
def create_shipment(shipment: Shipment):
    carrier = next((c for c in carriers if c["id"] == shipment.carrier_id), None)

    if not carrier:
        raise HTTPException(404, "Carrier not found")

    if carrier["status"] != "ACTIVE":
        raise HTTPException(400, "Carrier is not active")

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(400, "Weight exceeds carrier capacity")

    if any(s["order_reference"] == shipment.order_reference for s in shipments):
        raise HTTPException(400, "Order reference already exists")

    new = {"id": len(shipments) + 1, **shipment.model_dump()}
    shipments.append(new)
    return new


@app.get("/shipments")
def get_shipments():
    return shipments