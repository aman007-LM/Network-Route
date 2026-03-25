# app/schemas/node.py
from pydantic import BaseModel


class NodeCreate(BaseModel):
    name: str


class NodeResponse(BaseModel):
    id: int
    name: str
