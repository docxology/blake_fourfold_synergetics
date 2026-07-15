from pathlib import Path

import pytest

from fourfold_vision.argument_graph import build_argument_graph, extract_golden_thread, load_argument_graph, validate_argument_graph
from fourfold_vision.models import ArgumentEdge, ArgumentGraph, ArgumentNode, EpistemicStatus


ROOT = Path(__file__).resolve().parents[1]


def test_argument_graph_loads_and_extracts_golden_thread() -> None:
    graph = load_argument_graph(ROOT / "data/argument_graph.yaml")
    assert validate_argument_graph(graph) == ()
    thread = extract_golden_thread(graph)
    assert thread[0].node_id == "problem"
    assert any(node.node_id == "golden_string" for node in thread)
    assert thread[-1].node_id == "limits"


def test_invalid_argument_graph_reports_edges_and_path() -> None:
    graph = ArgumentGraph(nodes={}, edges=(ArgumentEdge("missing", "also_missing", "bad"),), golden_thread=("missing",))
    errors = validate_argument_graph(graph)
    assert "edge source missing: missing" in errors
    assert "edge target missing: also_missing" in errors
    with pytest.raises(ValueError):
        extract_golden_thread(graph)


def test_argument_graph_builder_preserves_typed_nodes() -> None:
    node = ArgumentNode("a", "A", "claim", ("source",), EpistemicStatus.FORMAL)
    graph = build_argument_graph((node,), (), ("a",))
    assert graph.nodes["a"].status is EpistemicStatus.FORMAL


def test_argument_graph_rejects_duplicate_nodes_and_unsourced_nodes() -> None:
    node = ArgumentNode("a", "A", "claim", ("source",), EpistemicStatus.FORMAL)
    with pytest.raises(ValueError):
        build_argument_graph((node, node), (), ("a",))
    graph = ArgumentGraph(
        nodes={"a": ArgumentNode("a", "A", "claim", (), EpistemicStatus.FORMAL)},
        edges=(),
        golden_thread=("a",),
    )
    assert "node has no source keys: a" in validate_argument_graph(graph)
