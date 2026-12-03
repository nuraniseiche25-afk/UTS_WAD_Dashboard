import json
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StrictInt

app = FastAPI(
    title="API Perpustakaan",
    description="Backend mini dashboard perpustakaan (UTS WAD).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class BukuIn(BaseModel):
    judul: str = Field(..., min_length=1)
    penulis: str = Field(..., min_length=1)
    kategori: str = Field(..., min_length=1)
    stok: StrictInt = Field(..., ge=0)


class Buku(BukuIn):
    id: int


SEED_FILE = Path(__file__).parent / "seed.json"
daftar_buku: List[Buku] = []


def muat_seed():
    with open(SEED_FILE, encoding="utf-8") as f:
        for item in json.load(f):
            daftar_buku.append(Buku(**item))


muat_seed()


@app.get("/buku", response_model=List[Buku], summary="Ambil semua buku")
def ambil_semua():
    return daftar_buku


@app.post("/buku", response_model=Buku, status_code=201, summary="Tambah buku baru")
def tambah_buku(data: BukuIn):
    id_baru = max((b.id for b in daftar_buku), default=0) + 1
    buku = Buku(id=id_baru, **data.model_dump())
    daftar_buku.append(buku)
    return buku


@app.delete("/buku/{id}", summary="Hapus buku berdasarkan id")
def hapus_buku(id: int):
    for b in daftar_buku:
        if b.id == id:
            daftar_buku.remove(b)
            return {"pesan": "Buku dihapus", "id": id}
    raise HTTPException(status_code=404, detail="Buku tidak ditemukan")