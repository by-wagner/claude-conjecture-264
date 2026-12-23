from collections.abc import Iterable, Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Edge:
    left: str
    right: str
    identity: float
    coverage: float


def _root(parent: dict[str, str], name: str) -> str:
    while parent[name] != name:
        parent[name] = parent[parent[name]]
        name = parent[name]
    return name


def _rank(edge: Edge) -> tuple[float, float, str, str]:
    return -edge.identity, -edge.coverage, edge.left, edge.right


def _consider(best: dict[str, Edge], group: str, edge: Edge) -> None:
    if group not in best or _rank(edge) < _rank(best[group]):
        best[group] = edge


def match_pairs(
    carriers: Mapping[str, bool],
    edges: Iterable[Edge],
    *,
    minimum_identity: float,
    minimum_coverage: float,
) -> tuple[dict[str, str], list[Edge]]:
    """Group qualifying links and select one directly linked mixed pair per group.

    Example: match_pairs(flags, edges, minimum_identity=0.85, minimum_coverage=0.70).
    """
    parent = {name: name for name in carriers}
    best: dict[str, Edge] = {}
    for edge in edges:
        if not (
            edge.identity >= minimum_identity and edge.coverage >= minimum_coverage
        ):
            continue
        root, other = sorted((_root(parent, edge.left), _root(parent, edge.right)))
        parent[other] = root
        # Same-status bridges join groups but cannot themselves become matches.
        if root != other and other in best:
            _consider(best, root, best.pop(other))
        if carriers[edge.left] == carriers[edge.right]:
            continue
        if not carriers[edge.left]:
            edge = Edge(edge.right, edge.left, edge.identity, edge.coverage)
        _consider(best, root, edge)

    groups = {name: _root(parent, name) for name in carriers}
    return groups, [best[key] for key in sorted(best)]
