from __future__ import annotations

import argparse
import json
from pathlib import Path

from .export import write_outputs
from .ingest import IngestError, ingest
from .pipeline import run_pipeline
from .report import write_markdown_report
from .schema import validate_graph_bundle
from .visualize import render_html


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run deterministic node hierarchy pipeline")
    parser.add_argument("--input", required=True, help="Source path or URL")
    parser.add_argument(
        "--source-type",
        default="text",
        choices=["text", "pdf", "youtube"],
        help="Input source type",
    )
    parser.add_argument("--out", default="outputs", help="Output directory")
    parser.add_argument("--title", default="Concept Graph Prototype", help="Project title")
    parser.add_argument("--html", default="graph.html", help="Visualizer file name in output dir (use 'none' to skip)")
    parser.add_argument("--report", default="report.md", help="Markdown report file name in output dir (use 'none' to skip)")
    parser.add_argument("--validate", action="store_true", help="Validate graph.json after generation")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        text = ingest(args.input, args.source_type)
    except IngestError as exc:
        raise SystemExit(f"Input error: {exc}") from exc
    result = run_pipeline(text=text, title=args.title)
    write_outputs(result=result, out_dir=args.out)
    graph_path = Path(args.out) / "graph.json"
    graph_bundle = json.loads(graph_path.read_text(encoding="utf-8"))
    if args.html.lower() != "none":
        render_html(graph_bundle, Path(args.out) / args.html)
    if args.report.lower() != "none":
        write_markdown_report(graph_bundle, Path(args.out) / args.report)
    if args.validate:
        validation_errors = validate_graph_bundle(graph_bundle)
        if validation_errors:
            for err in validation_errors:
                print(f"Validation error: {err}")
            raise SystemExit(2)
        print("Validation: OK")
    print(f"Generated {len(result.nodes)} nodes, {len(result.edges)} edges")
    print(
        "Quality:"
        f" depth={result.metrics['maxDepth']},"
        f" root_children={result.metrics['rootChildren']},"
        f" density={result.metrics['density']}"
    )
    print(f"Wrote outputs to {args.out}")


if __name__ == "__main__":
    main()
