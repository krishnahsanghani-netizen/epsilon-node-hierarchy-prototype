import unittest

from node_hierarchy.pipeline import run_pipeline
from node_hierarchy.schema import validate_graph_bundle


class SchemaTests(unittest.TestCase):
    def test_graph_bundle_validates(self) -> None:
        result = run_pipeline("A is concept. A causes B.", title="Schema")
        bundle = {
            "title": result.title,
            "nodes": [n.__dict__ for n in result.nodes],
            "edges": [e.__dict__ for e in result.edges],
            "hierarchy": result.hierarchy,
            "metrics": result.metrics,
        }
        errors = validate_graph_bundle(bundle)
        self.assertEqual(errors, [])

    def test_graph_bundle_detects_mismatch(self) -> None:
        bundle = {
            "title": "Bad",
            "nodes": [{"id": "n1", "label": "A"}],
            "edges": [{"source": "n1", "target": "missing", "relationship": "builds_on", "score": 0.5}],
            "hierarchy": {},
            "metrics": {
                "nodeCount": 2,
                "edgeCount": 1,
                "density": 1,
                "maxDepth": 1,
                "rootChildren": 1,
                "crossReferenceCount": 0,
            },
        }
        errors = validate_graph_bundle(bundle)
        self.assertTrue(any("unknown nodes" in e for e in errors))
        self.assertTrue(any("nodeCount" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
