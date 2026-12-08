from abc import ABC, abstractmethod

from ..evolution_types import Algorithm, Groove


# NOTE: Each instance owns a current generation
class GA(ABC):
    algorithm: Algorithm

    @abstractmethod
    def __init__(self) -> None:
        ...

    @abstractmethod
    def evolve(self, parents: list[int]) -> None:
        ...

    @abstractmethod
    def grooves(self) -> list[tuple[int, Groove]]:
        ...
