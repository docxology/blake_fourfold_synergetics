"""The non-linear source graph and its canonical readable path."""

from __future__ import annotations

from pathlib import Path

from .evidence import load_yaml
from .models import ArgumentEdge, ArgumentGraph, ArgumentNode, EpistemicStatus


# The graph deliberately exposes a path and an audit surface.  Keeping these
# names in code gives manuscript hydration and tests one source of truth for
# the interface described in the paper.
ARGUMENT_GRAPH_OUTPUTS = (
    "ordered golden-thread path",
    "validated source-backed graph",
)


def build_argument_graph(
    nodes: list[ArgumentNode] | tuple[ArgumentNode, ...],
    edges: list[ArgumentEdge] | tuple[ArgumentEdge, ...],
    golden_thread: list[str] | tuple[str, ...],
) -> ArgumentGraph:
    """Build a typed argument graph from already parsed source records."""

    node_ids = tuple(node.node_id for node in nodes)
    if any(not isinstance(node_id, str) or not node_id.strip() for node_id in node_ids):
        raise ValueError("argument graph node IDs must be non-empty strings")
    if len(set(node_ids)) != len(node_ids):
        raise ValueError("argument graph node IDs must be unique")
    if not golden_thread:
        raise ValueError("argument graph requires a non-empty golden thread")
    return ArgumentGraph({node.node_id: node for node in nodes}, tuple(edges), tuple(golden_thread))


def load_argument_graph(path: str | Path) -> ArgumentGraph:
    document = load_yaml(path)
    nodes = {
        item["id"]: ArgumentNode(
            node_id=item["id"],
            title=item["title"],
            kind=item["kind"],
            source_keys=tuple(item.get("source_keys", [])),
            status=EpistemicStatus(item["status"]),
        )
        for item in document.get("nodes", [])
    }
    edges = tuple(
        ArgumentEdge(item["source"], item["target"], item["relation"])
        for item in document.get("edges", [])
    )
    return build_argument_graph(tuple(nodes.values()), edges, tuple(document.get("golden_thread", [])))


def validate_argument_graph(
    graph: ArgumentGraph, citation_keys: set[str] | None = None
) -> tuple[str, ...]:
    errors: list[str] = []
    for node_id, node in graph.nodes.items():
        if not node.title:
            errors.append(f"node has no title: {node_id}")
        if not node.kind:
            errors.append(f"node has no kind: {node_id}")
        if not node.source_keys:
            errors.append(f"node has no source keys: {node_id}")
    for edge in graph.edges:
        if edge.source == edge.target:
            errors.append(f"edge cannot be a self-loop: {edge.source}")
        if edge.source not in graph.nodes:
            errors.append(f"edge source missing: {edge.source}")
        if edge.target not in graph.nodes:
            errors.append(f"edge target missing: {edge.target}")
        if not edge.relation:
            errors.append(f"edge has no relation: {edge.source} -> {edge.target}")
    if len(set(graph.golden_thread)) != len(graph.golden_thread):
        errors.append("golden thread repeats a node")
    for node_id in graph.golden_thread:
        if node_id not in graph.nodes:
            errors.append(f"golden thread node missing: {node_id}")
    if citation_keys is not None:
        for node in graph.nodes.values():
            for source_key in node.source_keys:
                if source_key not in citation_keys:
                    errors.append(f"{node.node_id} cites unknown source: {source_key}")
    pairs = {(edge.source, edge.target) for edge in graph.edges}
    for source, target in zip(graph.golden_thread, graph.golden_thread[1:]):
        if (source, target) not in pairs:
            errors.append(f"golden thread has no edge: {source} -> {target}")
    return tuple(errors)


def extract_golden_thread(graph: ArgumentGraph) -> tuple[ArgumentNode, ...]:
    errors = validate_argument_graph(graph)
    if errors:
        raise ValueError("invalid argument graph: " + "; ".join(errors))
    return tuple(graph.nodes[node_id] for node_id in graph.golden_thread)
