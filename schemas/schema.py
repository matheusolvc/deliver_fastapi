from decimal import Decimal
from typing import Optional
from pydantic import BaseModel
from database.models import OrderStatus

class UserSchema(BaseModel):
    username: str
    email: str
    password: str
    active: Optional[bool] = True
    admin: Optional[bool] = False
    
    class Config:
        from_attributes = True
        
class UserLoginSchema(BaseModel):
    email: str
    password: str
    
    class Config:
        from_attributes = True
        
class OrderSchema(BaseModel):
    user_id: int
    total_price: Decimal
    delivery_address: str
    status: Optional[OrderStatus] = OrderStatus.PENDING
    
    class Config:
        from_attributes = True