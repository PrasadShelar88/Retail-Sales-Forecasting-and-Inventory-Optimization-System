from pydantic import BaseModel, Field

class TrainResponse(BaseModel):
    message: str
    mae: float
    rmse: float
    rows_used: int
    features: list[str]

class ForecastRequest(BaseModel):
    store_id: str = Field(..., examples=["S001"])
    item_id: str = Field(..., examples=["I001"])
    horizon_days: int = Field(7, ge=1, le=30)

class ReplenishmentRequest(BaseModel):
    store_id: str
    item_id: str
    on_hand: int = Field(100, ge=0)
    lead_time_days: int = Field(7, ge=1, le=60)
    service_level: float = Field(0.95, gt=0.5, lt=0.999)
    ordering_cost: float = Field(300.0, gt=0)
    unit_cost: float = Field(100.0, gt=0)
    holding_rate: float = Field(0.2, gt=0, lt=1)

class GenerateDataRequest(BaseModel):
    stores: int = Field(4, ge=1, le=20)
    items: int = Field(8, ge=1, le=50)
    days: int = Field(365, ge=90, le=1095)
