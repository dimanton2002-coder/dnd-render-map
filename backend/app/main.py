import os
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .auth import current_user_from_header, get_or_create_user, verify_telegram_init_data
from .database import Base, engine, get_db
from .models import Location, User
from .schemas import AuthRequest, LocationCreate, LocationOut, LocationUpdate, UserOut

Base.metadata.create_all(bind=engine)

app = FastAPI(title="DND World Map API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    return {"ok": True}

@app.post("/api/auth/telegram", response_model=UserOut)
def auth_telegram(payload: AuthRequest, db: Session = Depends(get_db)):
    if payload.init_data:
        tg_user = verify_telegram_init_data(payload.init_data)
        telegram_id = str(tg_user["id"])
        username = tg_user.get("username")
        name = " ".join(x for x in [tg_user.get("first_name"), tg_user.get("last_name")] if x) or username
        return get_or_create_user(db, telegram_id, username, name)
    if os.getenv("DEV_AUTH", "true").lower() == "true":
        return get_or_create_user(db, "dev-master", "dev", payload.dev_name or "Dev Master")
    raise HTTPException(status_code=401, detail="init_data required")

@app.get("/api/me", response_model=UserOut)
def me(request: Request, db: Session = Depends(get_db)):
    return current_user_from_header(request, db)

@app.get("/api/locations", response_model=list[LocationOut])
def list_locations(request: Request, db: Session = Depends(get_db)):
    user = current_user_from_header(request, db)
    query = db.query(Location)
    if user.role != "master":
        query = query.filter(Location.is_public == True)
    return query.order_by(Location.id.asc()).all()

@app.post("/api/locations", response_model=LocationOut)
def create_location(payload: LocationCreate, request: Request, db: Session = Depends(get_db)):
    user = current_user_from_header(request, db)
    if user.role not in ["master", "editor"]:
        raise HTTPException(status_code=403, detail="Only master/editor can create locations")
    loc = Location(**payload.model_dump(), created_by_id=user.id)
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return loc

@app.patch("/api/locations/{location_id}", response_model=LocationOut)
def update_location(location_id: int, payload: LocationUpdate, request: Request, db: Session = Depends(get_db)):
    user = current_user_from_header(request, db)
    if user.role not in ["master", "editor"]:
        raise HTTPException(status_code=403, detail="Only master/editor can edit locations")
    loc = db.get(Location, location_id)
    if not loc:
        raise HTTPException(status_code=404, detail="Location not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(loc, key, value)
    db.commit()
    db.refresh(loc)
    return loc

@app.delete("/api/locations/{location_id}")
def delete_location(location_id: int, request: Request, db: Session = Depends(get_db)):
    user = current_user_from_header(request, db)
    if user.role != "master":
        raise HTTPException(status_code=403, detail="Only master can delete locations")
    loc = db.get(Location, location_id)
    if not loc:
        raise HTTPException(status_code=404, detail="Location not found")
    db.delete(loc)
    db.commit()
    return {"ok": True}

frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
