from typing import override

import neat
from neat.config import Config
from neat.genome import DefaultGenome
from neat.nn.feed_forward import FeedForwardNetwork

from ..evolution_types import Algorithm, Groove, Subdivision
from .genetic_algorithm import GA
from .neat_ga import NEAT
from .tree_ga import TreeGA


class MixGA(GA):
    algorithm = Algorithm.MIX
    def __init__(self) -> None:
        self.neat: NEAT = NEAT(config_path='mix-config')
        self.tree: TreeGA = TreeGA()
        self.id_map: dict[int, int] = {}

    @override
    def evolve(self, parents: list[int]) -> None:
        self.neat.evolve(parents)
        self.tree.evolve([self.id_map[p] for p in parents])

    @override
    def grooves(self) -> list[tuple[int, Groove]]:
        self.id_map = {}
        tree_population: list[tuple[int, Groove]] = self.tree.grooves()
        neat_population: list[tuple[int, DefaultGenome]] = list(self.neat.population.population.items())

        grooves: list[tuple[int, Groove]] = []
        for i in range(len(neat_population)):
            id: int = neat_population[i][0]
            genome: DefaultGenome = neat_population[i][1]
            tree: Groove = tree_population[i][1]

            groove = apply_neat(tree, genome, self.neat.config)
            grooves.append((id, groove))

            self.id_map[id] = i

        return grooves

def apply_neat(groove: Groove, genome: DefaultGenome, config: Config) -> Groove:
    network = neat.nn.FeedForwardNetwork.create(genome=genome, config=config)
    neat_groove: Groove = []
    for i in range(len(groove)):
        neat_groove.append(aux(groove[i], network, i))

    return neat_groove


def aux(subtrack: Subdivision, network: FeedForwardNetwork, track: int, start=0.0, end=1.0) -> Subdivision:
    subdivision: Subdivision = []
    if isinstance(subtrack[0], float):
        for i in range(len(subtrack)):
            time: float = calculate_point(i, len(subtrack), start, end)
            subdivision.append([network.activate([time])[track]])
    elif isinstance(subtrack[0], list):
        for i in range(len(subtrack)):
            substart: float = calculate_point(i, len(subtrack), start, end)
            subend: float = calculate_point(i + 1, len(subtrack), start, end)
            branch: Subdivision = aux(subtrack[i], network, track, substart, subend)  # pyright: ignore[reportArgumentType]
            subdivision.append(branch)

    return subdivision

def calculate_point(pos: int, count: int, start: float, end: float) -> float:
    return start + pos * (end - start) / count
