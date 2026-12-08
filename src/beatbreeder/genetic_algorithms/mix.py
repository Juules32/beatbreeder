from typing_extensions import override

from ..evolution_types import Groove, Subdivision
from .genetic_algorithm import GA
from .neat_ga import NEAT
from .tree_ga import TreeGA


class MixGA(GA):
    def __init__(self) -> None:
        self.neat: NEAT = NEAT()
        self.tree: TreeGA = TreeGA()

    @override
    def evolve(self, parents: list[int]) -> None:
        self.neat.evolve(parents)
        self.tree.evolve(parents)

    @override
    def grooves(self) -> list[tuple[int, Groove]]:
        rhythm_data: list[tuple[int, Groove]] = self.tree.grooves()
        for rhythm_datum in rhythm_data:
            rhythm: Groove = rhythm_datum[1]

            timepoints: list[list[float]] = calculate_time_points(rhythm)

            print(timepoints[0])


def calculate_time_points(groove: Groove) -> list[list[float]]:
    time_points: list[list[float]] = []
    for track in groove:
        time_points.append(aux(track))

    return time_points


def aux(subtrack: Subdivision, start=0.0, end=16.0) -> list[float]:
    if len(subtrack) < 2:
        return [start]

    subtimes: list[float] = []
    if isinstance(subtrack[0], float):
        for i in range(len(subtrack)):
            subtimes.append(calculate_point(i, len(subtrack), start, end))
    elif isinstance(subtrack[0], list):
        for i in range(len(subtrack)):
            substart: float = calculate_point(i, len(subtrack), start, end)
            subend: float = calculate_point(i + 1, len(subtrack), start, end)
            branch: list[float] = aux(subtrack[i], substart, subend)
            for time in branch:
                subtimes.append(time)

    return subtimes

def calculate_point(pos: int, count: int, start: float, end: float) -> float:
    return start + pos * (end - start) / count
