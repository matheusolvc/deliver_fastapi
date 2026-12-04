from pydantic import BaseModel
from typing import Optional

class UserSchema(BaseModel):
    username: str
    email: str
    password: str
    active: Optional[bool] = True
    admin: Optional[bool] = False
    
    class Config:
        from_attributes = True