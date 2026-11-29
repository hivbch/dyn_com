
import sys
from pathlib import Path

import networkx as nx

# Додаємо src до шляху імпорту
sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent / "src")
)

from dynamic_communities import create_social_graph
from graph_evolution import create_graph_snapshots


def test_create_social_graph():
    """Перевірка створення початкового соціального графа."""

    graph = create_social_graph()

    assert isinstance(graph, nx.Graph)
    assert graph.number_of_nodes() == 8
    assert graph.number_of_edges() == 11


def test_social_graph_is_connected():
    """Перевірка зв'язності початкового графа."""

    graph = create_social_graph()

    assert nx.is_connected(graph)


def test_create_graph_snapshots():
    """Перевірка кількості вершин і ребер у часових зрізах."""

    snapshots = create_graph_snapshots()

    assert len(snapshots) == 4

    expected_nodes = [8, 10, 10, 12]
    expected_edges = [11, 15, 16, 21]

    for index, graph in enumerate(snapshots.values()):
        assert graph.number_of_nodes() == expected_nodes[index]
        assert graph.number_of_edges() == expected_edges[index]


def test_snapshots_are_networkx_graphs():
    """Перевірка типу об'єктів часових зрізів."""

    snapshots = create_graph_snapshots()

    for graph in snapshots.values():
        assert isinstance(graph, nx.Graph)
