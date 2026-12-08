from typing import override

from beatbreeder.genetic_algorithms.visualize import visualize
import neat
import numpy as np
from neat.config import Config
from neat.population import Population

from ..evolution_types import POPULATION_SIZE, STEPS, Groove
from .genetic_algorithm import GA


class NEAT(GA):
    def __init__(self, config_path: str = 'cppn-config'):
        self.config: Config = neat.Config(
            neat.DefaultGenome,
            neat.DefaultReproduction,
            neat.DefaultSpeciesSet,
            neat.DefaultStagnation,
            config_path
        )
        self.config.genome_config.add_activation("square", square)  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        self.config.genome_config.add_activation("triangle", triangle) # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        self.population: Population = neat.Population(self.config)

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

            groove: Groove = [[] for _ in range(5)]
            for step in range(STEPS):
                normalized_step = 1/16 * step
                hits: list[float] = network.activate([normalized_step])
                for i in range(5):
                    groove[i].append([max(0.0, hits[i])])  # pyright: ignore[reportArgumentType]
            population.append((id, groove))

        # Create visualization to file
        # node_names = {
        #     -1: "Time",
        #     0: "Hi-hat",
        #     1: "Snare",
        #     2: "Tom high",
        #     3: "Tom low",
        #     4: "Kick"
        # }
        # visualize(self.config, list(self.population.population.items())[0][1], list(self.population.population.keys())[0], node_names=node_names)
        return population

def square(x: float) -> float:
    return 1.0 if np.sin(x) >= 0 else -1.0

def triangle(x: float) -> float:
    return (2.0 / np.pi) * np.arcsin(np.sin(x))  # pyright: ignore[reportAny]
