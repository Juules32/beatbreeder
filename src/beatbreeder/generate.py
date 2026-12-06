from .evolution_types import Algorithm
from .genetic_algorithms.basic import BasicGA
from .genetic_algorithms.genetic_algorithm import GA
from .genetic_algorithms.neat_ga import NEAT
from .genetic_algorithms.neat_nested import NEATNested
from .genetic_algorithms.random import RandomGA
from .genetic_algorithms.tree_ga import TreeGA


def create_ga(algorithm: Algorithm, seed: bytes | None = None) -> GA:
    match algorithm:
        case Algorithm.RANDOM:
            return RandomGA(seed)
        case Algorithm.BASIC:
            return BasicGA(seed)
        case Algorithm.TREE:
            return TreeGA(seed)
        case Algorithm.NEAT:
            return NEAT(seed)
        case Algorithm.NEATNESTED:
            return NEATNested(seed)
