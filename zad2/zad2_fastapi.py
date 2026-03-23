from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

rooms = {
    "P223": "Laboratorium na drugim pietrze",
    "P001": "Sala konferencyjna przy recepcji",
}

reservations = {
    "P223": [
        {"who": "Adam", "when": "2024-03-21"},
    ],
    "P001": [],
}


class RoomPayload(BaseModel):
    name: str
    description: str


class ReservationPayload(BaseModel):
    who: str
    when: str


def normalize_room_name(room: str) -> str:
    return room.strip().upper()


def is_valid_date(date_text: str) -> bool:
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def format_date(date_text: str) -> str:
    return datetime.strptime(date_text, "%Y-%m-%d").strftime("%d-%m-%Y")


def room_missing_response(room: str) -> dict:
    return {"state": "ERROR", "message": f"Nie mam pokoju {room}."}


def total_reservations() -> int:
    return sum(len(room_reservations) for room_reservations in reservations.values())


@app.get("/")
async def root():
    return {
        "state": "OK",
        "data": {
            "rooms": len(rooms),
            "reservations": total_reservations(),
            "message": "System rezerwacji pomieszczen dziala poprawnie.",
        },
    }


@app.get("/clear")
async def clear_data():
    try:
        rooms.clear()
        reservations.clear()
        return {"state": "OK"}
    except Exception:
        return {"state": "ERROR"}


@app.get("/rooms")
async def get_rooms():
    return {"state": "OK", "rooms": sorted(rooms.keys())}


@app.get("/reservations/{room}")
async def get_reservations(room: str):
    room_name = normalize_room_name(room)
    if room_name not in rooms:
        return room_missing_response(room)

    return {"state": "OK", "data": reservations[room_name]}


@app.get("/print/rooms")
async def print_rooms():
    data = [f"Pokoj {name} {description}" for name, description in sorted(rooms.items())]
    return {"state": "OK", "data": data}


@app.get("/print/reservations/{room}")
async def print_reservations(room: str):
    room_name = normalize_room_name(room)
    if room_name not in rooms:
        return room_missing_response(room)

    data = [
        f"{reservation['who']} zarezerwowal termin {format_date(reservation['when'])}"
        for reservation in reservations[room_name]
    ]
    return {"state": "OK", "data": data}


@app.post("/rooms/add")
async def add_room(payload: RoomPayload):
    room_name = normalize_room_name(payload.name)
    if room_name in rooms:
        return {
            "state": "ERROR",
            "data": {
                "room": room_name,
                "message": f"Pokoj {room_name} jest juz w systemie",
            },
        }

    rooms[room_name] = payload.description.strip()
    reservations[room_name] = []
    return {
        "state": "OK",
        "data": {
            "room": room_name,
            "message": f"Pokoj {room_name} zostal dodany do systemu",
        },
    }


@app.post("/reservations/{room}/add")
async def add_reservation(room: str, payload: ReservationPayload):
    room_name = normalize_room_name(room)
    if room_name not in rooms:
        return room_missing_response(room)

    if not is_valid_date(payload.when):
        return {
            "state": "ERROR",
            "message": "Niepoprawny format daty. Uzyj formatu YYYY-MM-DD.",
        }

    if any(reservation["when"] == payload.when for reservation in reservations[room_name]):
        return {
            "state": "ERROR",
            "message": f"Termin {payload.when} dla pokoju {room_name} jest juz zajety.",
        }

    reservation = {"who": payload.who.strip(), "when": payload.when}
    reservations[room_name].append(reservation)
    return {
        "state": "OK",
        "data": {
            "room": room_name,
            "reservation": reservation,
            "message": f"Rezerwacja dla pokoju {room_name} zostala dodana.",
        },
    }