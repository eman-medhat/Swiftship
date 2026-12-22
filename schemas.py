"""Pydantic schemas: every tool output is validated against one of these."""
from typing import Literal
from pydantic import BaseModel, Field

class Shipment(BaseModel):
    ID: int = Field(ge=1)
    Warehouse_block: Literal["A", "B", "C", "D", "F"]
    Mode_of_Shipment: Literal["Ship", "Road", "Flight"]
    Customer_care_calls: int = Field(ge=0)
    Customer_rating: int = Field(ge=1, le=5)
    Cost_of_the_Product: int = Field(ge=0)
    Prior_purchases: int = Field(ge=0)
    Product_importance: Literal["low", "medium", "high"]
    Discount_offered: int = Field(ge=0, le=100)
    Weight_in_gms: int = Field(gt=0)

class ShipmentResult(BaseModel):
    shipment: Shipment | None = None
    error: str | None = None

class RiskResult(BaseModel):
    shipment_id: int
    late_probability: float | None = Field(default=None, ge=0, le=1)
    risk: Literal["low", "medium", "high"] | None = None
    error: str | None = None

class GroupStat(BaseModel):
    group: str
    late_rate: float = Field(ge=0, le=1)
    count: int = Field(ge=0)

class StatsResult(BaseModel):
    group_by: str
    groups: list[GroupStat]

class Hit(BaseModel):
    source: str
    text: str

class SearchResult(BaseModel):
    results: list[Hit] = []
    error: str | None = None

class TicketResult(BaseModel):
    saved: bool
    file: str | None = None
    error: str | None = None

class Answer(BaseModel):
    reply: str = Field(description="Answer to the user")
    sources: list[str] = Field(default_factory=list, description="Policy files or URLs used")
