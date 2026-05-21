from app.services.executor import _ordered_nodes


def test_ordered_nodes_follows_edges():
    workflow = {
        "nodes": [{"id": "b"}, {"id": "a"}, {"id": "c"}],
        "edges": [{"source": "a", "target": "b"}, {"source": "b", "target": "c"}],
    }
    assert [node["id"] for node in _ordered_nodes(workflow)] == ["a", "b", "c"]
