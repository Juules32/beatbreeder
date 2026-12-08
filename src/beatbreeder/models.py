from typing import Annotated

from pydantic import BaseModel, Field

from .evolution_types import MAX_PARENTS, POPULATION_SIZE, Algorithm, Groove


class GenerateRequest(BaseModel):
    algorithm: Algorithm = Algorithm.RANDOM
    gid: str | None = None
    pids: Annotated[list[int], Field(max_length=MAX_PARENTS)] = []
    seed: int | None = None

class GenerateResponse(BaseModel):
    gid: str
    algorithm: Algorithm
    grooves: Annotated[list[tuple[int, Groove]], Field(max_length=POPULATION_SIZE)]

class SaveRequest(BaseModel):
    gid: str
    id: int

class SaveResponse(BaseModel):
    id: int

class SavedSolution(BaseModel):
    id: int
    groove: Groove
