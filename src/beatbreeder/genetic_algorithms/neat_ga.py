import copy
import pickle
from itertools import count
from typing import Any, override

import neat
from neat.config import Config
from neat.genome import DefaultGenome
from neat.innovation import InnovationTracker
from neat.population import Population

from ..evolution_types import (
    POPULATION_SIZE,
    STEPS,
    TRACKS,
    Algorithm,
    Groove,
    Subdivision,
)
from .genetic_algorithm import GA


class NEAT(GA):
    algorithm = Algorithm.NEAT

    def __init__(self, seed: bytes | None = None, config_path: str = 'cppn-config'):
        self.config: Config = neat.Config(
            neat.DefaultGenome,
            neat.DefaultReproduction,
            neat.DefaultSpeciesSet,
            neat.DefaultStagnation,
            config_path
        )
        self.population: Population = neat.Population(self.config)
        if seed is not None:
            self.seed_population(seed)

    def seed_population(self, seed: bytes) -> None:
        genome_config: Any = self.config.genome_config
        reproduction: Any = self.population.reproduction
        individual: Any = pickle.loads(seed)
        individual.key = next(reproduction.genome_indexer) # The saved key could collide with keys made by this population!

        # Make new node ids and innovation numbers continue after the seed's, so mutations can't collide with them
        genome_config.node_indexer = count(max(individual.nodes) + 1)
        reproduction.innovation_tracker = InnovationTracker(max((c.innovation for c in individual.connections.values()), default=0))
        genome_config.innovation_tracker = reproduction.innovation_tracker

        population: dict[int, DefaultGenome] = {individual.key: individual}
        for _ in range(POPULATION_SIZE - 1):
            child: Any = copy.deepcopy(individual)
            child.key = next(reproduction.genome_indexer)
            child.mutate(genome_config)
            population[child.key] = child

        self.population.population = population
        self.population.species = neat.DefaultSpeciesSet(self.config.species_set_config, self.population.reporters)
        self.population.species.speciate(self.config, population, self.population.generation)

    @override
    def genome(self, id: int) -> bytes:
        return pickle.dumps(self.population.population[id])

    @override
    def evolve(self, parents: list[int]) -> None:
        for parent in parents:
            self.population.population[parent].fitness = 1

        for id in self.population.population:
            if id in parents:
                self.population.population[id].fitness = 1
            else:
                self.population.population[id].fitness = 0

        self.population.population = self.population.reproduction.reproduce(
            self.config,
            self.population.species,
            POPULATION_SIZE,
            self.population.generation
        )

        self.population.species.speciate(
            self.config,
            self.population.population,
            self.population.generation
        )

        self.population.generation += 1

    @override
    def grooves(self) -> list[tuple[int, Groove]]:
        population: list[tuple[int, Groove]] = []
        for id, genome in self.population.population.items():
            network = neat.nn.FeedForwardNetwork.create(genome=genome, config=self.config)

            groove: Groove = []
            for instrument in range(TRACKS):
                track: Subdivision = []
                for step in range(STEPS):
                    value: float = network.activate((instrument, step))[0]
                    velocity: list[float] = [value] if value > 0.0 else [0.0]
                    track.append(velocity)
                groove.append(track)
            population.append((id, groove))
        return population
