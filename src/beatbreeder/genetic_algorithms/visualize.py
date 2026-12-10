# Adapted from https://github.com/CodeReclaimers/neat-python/blob/master/examples/xor/visualize.py
import os
import warnings

import graphviz  # pyright: ignore[reportMissingTypeStubs]
from neat.config import Config
from neat.genome import DefaultGenome


def visualize(config: Config, genome: DefaultGenome, genome_id: int, node_names: dict[int, str]) -> None:
    output_dir = "graphs"
    os.makedirs(output_dir, exist_ok=True)

    filename = os.path.join(
        output_dir,
        f"genome_{genome_id}"
    )

    draw_net(config, genome, view=False, filename=filename, fmt="png", node_names=node_names)

def draw_net(config: Config, genome: DefaultGenome, view: bool=False, filename: str|None=None, node_names: dict[str, str]|None=None, show_disabled: bool=True, prune_unused: bool=False,
            node_colors: dict[str, str]|None=None, fmt: str='svg') -> None:
    """ Receives a genome and draws a neural network with arbitrary topology. """
    # Attributes for network nodes.
    if graphviz is None:
        warnings.warn("This display is not available due to a missing optional dependency (graphviz)")
        return

    # If requested, use a copy of the genome which omits all components that won't affect the output.
    if prune_unused:
        genome = genome.get_pruned_copy(config.genome_config) # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]

    if node_names is None:
        node_names = {}

    assert type(node_names) is dict

    if node_colors is None:
        node_colors = {}

    assert type(node_colors) is dict

    node_attrs = {
        'shape': 'circle',
        'fontsize': '9',
        'height': '0.2',
        'width': '0.2'}

    dot = graphviz.Digraph(format=fmt, node_attr=node_attrs)

    inputs = set()
    for k in config.genome_config.input_keys:  # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        inputs.add(k)
        name = node_names.get(k, str(k))
        input_attrs = {'style': 'filled', 'shape': 'box', 'fillcolor': node_colors.get(k, 'lightgray')}
        dot.node(name, _attributes=input_attrs)

    outputs = set()
    for k in config.genome_config.output_keys:# pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        outputs.add(k)
        node = genome.nodes[k]
        name = node_names.get(k, str(k))
        node_attrs = {'style': 'filled', 'fillcolor': node_colors.get(k, 'lightblue'),
            'label': f'{name}\n{node.activation}\nbias: {node.bias:.3f}'
        }

        dot.node(name, _attributes=node_attrs)

    used_nodes = set(genome.nodes.keys())# pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
    for n in used_nodes:
        if n in inputs or n in outputs:
            continue

        attrs = {'style': 'filled',
                'fillcolor': node_colors.get(n, 'white'),
                'label': f'{genome.nodes[n].activation}\nbias: {genome.nodes[n].bias:.3f}'
        }
        dot.node(str(n), _attributes=attrs)

    for cg in genome.connections.values():# pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
        if cg.enabled or show_disabled:
            # if cg.input not in used_nodes or cg.output not in used_nodes:
            #    continue
            input, output = cg.key
            a = node_names.get(input, str(input))
            b = node_names.get(output, str(output))
            style = 'solid' if cg.enabled else 'dotted'
            color = 'green' if cg.weight > 0 else 'red'
            width = str(0.1 + abs(cg.weight / 5.0))
            dot.edge(a, b, label=f'{cg.weight:.3f}', _attributes={'style': style, 'color': color, 'penwidth': width, 'fontcolor': color, 'fontsize': '10'})

    dot.render(filename, view=view)
