from pydantic import BaseModel, Field

class UserOut(BaseModel):
    id: int
    telegram_id: str
    username: str | None = None
    name: str | None = None
    role: str
    class Config:
        from_attributes = True

class AuthRequest(BaseModel):
    init_data: str | None = None
    dev_name: str | None = None

class LocationBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    type: str = "city"
    x: float
    y: float
    public_description: str = ""
    gm_notes: str = ""
    is_public: bool = True

class LocationCreate(LocationBase):
    pass

class LocationUpdate(BaseModel):
    title: str | None = None
    type: str | None = None
    x: float | None = None
    y: float | None = None
    public_description: str | None = None
    gm_notes: str | None = None
    is_public: bool | None = None

class LocationOut(LocationBase):
    id: int
    class Config:
        from_attributes = True
