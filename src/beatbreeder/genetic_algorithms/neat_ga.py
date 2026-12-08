from typing import override

import neat
from neat.config import Config
from neat.genome import DefaultGenome
from neat.population import Population
from neat.species import DefaultSpeciesSet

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

    def __init__(self, config_path: str = 'cppn-config'):
        self.config: Config = neat.Config(
            neat.DefaultGenome,
            neat.DefaultReproduction,
            neat.DefaultSpeciesSet,
            neat.DefaultStagnation,
            config_path
        )
        self.population: Population = neat.Population(self.config)

    # Pickle only what neat's Checkpointer saves: neat.Population holds an itertools.count, which can't be pickled from Python 3.14
    @override
    def __getstate__(self) -> tuple[Config, dict[int, DefaultGenome], DefaultSpeciesSet, int]:
        return self.config, self.population.population, self.population.species, self.population.generation

    def __setstate__(self, state: tuple[Config, dict[int, DefaultGenome], DefaultSpeciesSet, int]) -> None:
        config, genomes, species, generation = state
        self.config = config
        self.population = neat.Population(config, (genomes, species, generation))
        self.population.reproduction.innovation_tracker = config.genome_config.innovation_tracker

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
