# DND World Map

MVP интерактивной карты мира для D&D: React + Leaflet + FastAPI + PostgreSQL/SQLite. Подходит для деплоя на Render.

## Что уже есть

- карта с масштабированием;
- пины локаций;
- описание локации;
- скрытые заметки мастера;
- роли master/editor/player на backend;
- SQLite для простого локального запуска;
- PostgreSQL на Render через `render.yaml`.

## Локальный запуск без Docker

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API будет тут: http://localhost:8000/api/health

### Frontend

Во втором терминале:

```bash
cd frontend
npm install
npm run dev
```

Открыть: http://localhost:5173

## Локальный запуск только backend через Docker

```bash
docker compose up --build
```

## Как заменить карту

Замени файл:

```text
frontend/public/map.svg
```

на свою карту, например `map.jpg`, и в `frontend/src/main.tsx` замени:

```tsx
<ImageOverlay url="/map.svg" bounds={bounds}/>
```

на:

```tsx
<ImageOverlay url="/map.jpg" bounds={bounds}/>
```

Если карта другого размера, поменяй bounds:

```ts
const bounds: L.LatLngBoundsExpression = [[0,0],[HEIGHT,WIDTH]];
```

## Деплой на Render

1. Создай новый GitHub-репозиторий и залей туда этот проект.
2. На Render нажми **New → Blueprint**.
3. Выбери репозиторий.
4. Render прочитает `render.yaml` и создаст:
   - Web Service `dnd-world`;
   - PostgreSQL `dnd-world-db`.
5. После деплоя открой URL вида `https://dnd-world.onrender.com`.

## Важное про роли

Сейчас включён dev-режим:

```env
DEV_AUTH=true
MASTER_IDS=dev-master
```

Это удобно для первого теста. Позже можно включить реальную Telegram-авторизацию и указать числовые Telegram ID мастеров.

## Что делать дальше

Следующий шаг — добавить Telegram Login/Mini App так, чтобы приложение узнавало реального пользователя и назначало роль по Telegram ID.
