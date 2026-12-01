from typing import override

from beatbreeder.genetic_algorithms.neat_preevolve import evolve, simple_beat_fitness
import neat
from neat.config import Config
from neat.population import Population

from ..evolution_types import POPULATION_SIZE, STEPS, TRACKS, Groove, Subdivision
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
        self.population: Population = neat.Population(self.config)
        # self.pre_evolve(1000)
        #self.population: Population = evolve(self.config, simple_beat_fitness, 1000)
        #for _, genome in list(self.population.population.items()):
        #    print(f"{genome.fitness} \n")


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

    def pre_evolve(self, generations: int):
        for _ in range(generations):
            self.population = simple_beat_fitness(self.population, self.config)

            self.population.population = self.population.reproduction.reproduce(
                self.config,
                self.population.species,
                150,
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
            #for instrument in range(TRACKS):
            #    track: Subdivision = []
            #    for step in range(STEPS):
            #        hihat, snare, midtom, lowtom, kick = network.activate((instrument, step))
            #        velocity: list[float] = [value] if value > 0.0 else [0.0]
            #        track.append(velocity)
            #    groove.append(track)
            for step in range(STEPS):
                hits: list[float] = network.activate([step])
                for i in range(5):
                    groove[i].append([max(0.0, hits[i])])  # pyright: ignore[reportArgumentType]
            population.append((id, groove))
        return population
