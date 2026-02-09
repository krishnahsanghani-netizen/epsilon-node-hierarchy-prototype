import unittest
from pathlib import Path

from node_hierarchy.pipeline import run_pipeline
from node_hierarchy.report import write_markdown_report
from node_hierarchy.visualize import render_html


class PipelineTests(unittest.TestCase):
    def test_pipeline_generates_nodes_edges_and_hierarchy(self) -> None:
        text = (
            "A receptor is a protein that binds ligand. "
            "Signal transduction causes second messenger release. "
            "Second messenger leads to kinase activation."
        )
        result = run_pipeline(text, title="Test")

        self.assertGreaterEqual(len(result.nodes), 2)
        self.assertIsInstance(result.hierarchy, dict)
        self.assertIn("root", result.hierarchy)
        self.assertIn("metrics", result.__dict__)
        self.assertIn("maxDepth", result.metrics)

    def test_nodes_have_unique_ids(self) -> None:
        text = "Cell signaling is a process. Cell signaling leads to adaptation."
        result = run_pipeline(text, title="IDs")
        ids = [n.id for n in result.nodes]
        self.assertEqual(len(ids), len(set(ids)))

    def test_hierarchy_quality_block_present(self) -> None:
        text = (
            "A is a system. A causes B. B causes C. C requires D. "
            "D is a process used in E. E contrasts with F."
        )
        result = run_pipeline(text, title="Quality")
        quality = result.hierarchy.get("quality", {})
        self.assertIn("maxDepth", quality)
        self.assertIn("rootChildren", quality)
        self.assertGreaterEqual(quality.get("rootChildren", 0), 1)

    def test_root_children_quality_floor(self) -> None:
        text = (
            "Metabolism is a network. Catabolism causes energy release. "
            "Anabolism requires ATP. Glycolysis leads to pyruvate. "
            "Citric acid cycle is a process. Oxidative phosphorylation drives ATP synthesis."
        )
        result = run_pipeline(text, title="RootFloor")
        self.assertGreaterEqual(result.metrics.get("rootChildren", 0), 3)

    def test_visualizer_writes_html(self) -> None:
        text = "A is a concept. A causes B. B leads to C."
        result = run_pipeline(text, title="Viz")
        bundle = {
            "title": result.title,
            "nodes": [n.__dict__ for n in result.nodes],
            "edges": [e.__dict__ for e in result.edges],
            "hierarchy": result.hierarchy,
            "metrics": result.metrics,
        }
        out = Path("outputs/test_graph.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        render_html(bundle, out)
        self.assertTrue(out.exists())
        self.assertIn("Viz", out.read_text(encoding="utf-8"))

    def test_report_writes_markdown(self) -> None:
        text = "A is concept. A causes B. B causes C."
        result = run_pipeline(text, title="Report")
        bundle = {
            "title": result.title,
            "nodes": [n.__dict__ for n in result.nodes],
            "edges": [e.__dict__ for e in result.edges],
            "hierarchy": result.hierarchy,
            "metrics": result.metrics,
        }
        out = Path("outputs/test_report.md")
        out.parent.mkdir(parents=True, exist_ok=True)
        write_markdown_report(bundle, out)
        content = out.read_text(encoding="utf-8")
        self.assertIn("# Report Report", content)
        self.assertIn("## Metrics", content)


if __name__ == "__main__":
    unittest.main()
