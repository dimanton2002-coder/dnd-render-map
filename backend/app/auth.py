import hashlib
import hmac
import json
import os
import time
from urllib.parse import parse_qsl
from fastapi import HTTPException, Request
from sqlalchemy.orm import Session
from .models import User

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MASTER_IDS = {x.strip() for x in os.getenv("MASTER_IDS", "").split(",") if x.strip()}
DEV_AUTH = os.getenv("DEV_AUTH", "true").lower() == "true"

def verify_telegram_init_data(init_data: str) -> dict:
    if not BOT_TOKEN:
        raise HTTPException(status_code=500, detail="BOT_TOKEN is not configured")
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise HTTPException(status_code=401, detail="Telegram hash is missing")
    auth_date = int(pairs.get("auth_date", "0"))
    if time.time() - auth_date > 86400:
        raise HTTPException(status_code=401, detail="Telegram auth data expired")
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(status_code=401, detail="Telegram auth data is invalid")
    user_raw = pairs.get("user")
    if not user_raw:
        raise HTTPException(status_code=401, detail="Telegram user is missing")
    return json.loads(user_raw)

def get_or_create_user(db: Session, telegram_id: str, username: str | None, name: str | None) -> User:
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    role = "master" if telegram_id in MASTER_IDS else "player"
    if not user:
        user = User(telegram_id=telegram_id, username=username, name=name, role=role)
        db.add(user)
    else:
        user.username = username
        user.name = name
        if telegram_id in MASTER_IDS:
            user.role = "master"
    db.commit()
    db.refresh(user)
    return user

def current_user_from_header(request: Request, db: Session) -> User:
    telegram_id = request.headers.get("x-dnd-user-id")
    if not telegram_id:
        if DEV_AUTH:
            telegram_id = "dev-master"
        else:
            raise HTTPException(status_code=401, detail="Not authenticated")
    user = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not user:
        role = "master" if telegram_id in MASTER_IDS or telegram_id == "dev-master" else "player"
        user = User(telegram_id=telegram_id, name=telegram_id, role=role)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user
