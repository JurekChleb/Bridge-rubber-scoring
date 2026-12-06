import datetime
import json
import os
import secrets
import sqlite3
from typing import Literal
from urllib.parse import unquote

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from scoring import score

PIN = os.environ["BRIDGE_PIN"]
db = sqlite3.connect(os.environ.get("BRIDGE_DB", "data/bridge.db"), isolation_level=None)
db.row_factory = sqlite3.Row
db.execute(
    "CREATE TABLE IF NOT EXISTS meetings (id INTEGER PRIMARY KEY, name TEXT, date TEXT,"
    " players TEXT, deals TEXT DEFAULT '[]', finished INTEGER DEFAULT 0)"
)
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

Name = Field(min_length=1, max_length=40)


class Players(BaseModel):
    N: str = Name
    E: str = Name
    S: str = Name
    W: str = Name


class Meeting(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    date: datetime.date
    players: Players


class Deal(BaseModel):
    declarer: Literal["N", "E", "S", "W"]
    level: int = Field(ge=1, le=7)
    suit: Literal["C", "D", "H", "S", "NT"]
    doubled: int = Field(ge=0, le=2)
    tricks: int = Field(ge=0, le=13)


def pin(x_pin: str = Header("")):
    if not secrets.compare_digest(unquote(x_pin).encode(), PIN.encode()):
        raise HTTPException(401, "Błędny PIN")


def load(id):
    row = db.execute("SELECT * FROM meetings WHERE id = ?", (id,)).fetchone()
    if not row:
        raise HTTPException(404, "Nie ma takiego spotkania")
    m = dict(row)
    m["players"] = json.loads(m["players"])
    m["deals"] = json.loads(m["deals"])
    m["finished"] = bool(m["finished"])
    m["score"] = score(m["deals"], m["finished"])
    return m


def save_deals(id, deals):
    db.execute("UPDATE meetings SET deals = ? WHERE id = ?", (json.dumps(deals), id))
    return load(id)


def open_deals(id):
    m = load(id)
    if m["finished"]:
        raise HTTPException(409, "Spotkanie jest zakończone")
    return m["deals"]


@app.get("/")
async def index():
    return FileResponse("static/index.html")


@app.get("/api/meetings")
async def meetings():
    ids = db.execute("SELECT id FROM meetings ORDER BY date DESC, id DESC").fetchall()
    return [{k: v for k, v in load(i["id"]).items() if k != "deals"} for i in ids]


@app.post("/api/meetings", dependencies=[Depends(pin)])
async def create(m: Meeting):
    cur = db.execute(
        "INSERT INTO meetings (name, date, players) VALUES (?, ?, ?)",
        (m.name, m.date.isoformat(), m.players.model_dump_json()),
    )
    return load(cur.lastrowid)


@app.get("/api/meetings/{id}")
async def meeting(id: int):
    return load(id)


@app.post("/api/meetings/{id}/deals", dependencies=[Depends(pin)])
async def add_deal(id: int, deal: Deal):
    return save_deals(id, open_deals(id) + [deal.model_dump()])


@app.put("/api/meetings/{id}/deals/{no}", dependencies=[Depends(pin)])
async def fix_deal(id: int, no: int, deal: Deal):
    deals = open_deals(id)
    if not 1 <= no <= len(deals):
        raise HTTPException(404, "Nie ma takiego rozdania")
    deals[no - 1] = deal.model_dump()
    return save_deals(id, deals)


@app.delete("/api/meetings/{id}/deals/last", dependencies=[Depends(pin)])
async def delete_last_deal(id: int):
    return save_deals(id, open_deals(id)[:-1])


@app.post("/api/meetings/{id}/finish", dependencies=[Depends(pin)])
async def finish(id: int):
    open_deals(id)
    db.execute("UPDATE meetings SET finished = 1 WHERE id = ?", (id,))
    return load(id)
