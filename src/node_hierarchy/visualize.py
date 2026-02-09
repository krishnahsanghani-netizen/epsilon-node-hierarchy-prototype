from __future__ import annotations

import json
from pathlib import Path


HTML_TEMPLATE = """<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>{title}</title>
  <style>
    :root {{
      --bg: #0b1220;
      --panel: #121c31;
      --line: #35507e;
      --text: #f2f5ff;
      --muted: #9db2d8;
      --node: #67b8ff;
      --edge: #78a6ff;
      --accent: #ffbf69;
    }}
    body {{ margin: 0; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; background: radial-gradient(circle at 20% 10%, #162746 0%, var(--bg) 45%); color: var(--text); }}
    .wrap {{ display: grid; grid-template-columns: 340px 1fr; min-height: 100vh; }}
    .panel {{ padding: 20px; background: linear-gradient(180deg, rgba(18,28,49,.95), rgba(8,14,25,.95)); border-right: 1px solid #243a63; }}
    .panel h1 {{ font-size: 18px; margin: 0 0 8px; }}
    .panel p {{ color: var(--muted); font-size: 12px; line-height: 1.45; }}
    .metric {{ font-size: 12px; color: var(--muted); margin: 8px 0; }}
    .legend {{ margin-top: 16px; display: grid; gap: 8px; }}
    .chip {{ font-size: 11px; padding: 5px 8px; border-radius: 999px; background: #162848; border: 1px solid #27406e; width: fit-content; }}
    #graph {{ width: 100%; height: 100vh; }}
    .hint {{ position: fixed; right: 14px; bottom: 10px; font-size: 11px; color: var(--muted); background: rgba(10,16,30,.7); border: 1px solid #253a60; padding: 6px 8px; border-radius: 8px; }}
  </style>
</head>
<body>
  <div class=\"wrap\">
    <aside class=\"panel\">
      <h1>{title}</h1>
      <p>Deterministic concept graph and hierarchy prototype.</p>
      <div class=\"metric\">Nodes: <b>{node_count}</b></div>
      <div class=\"metric\">Edges: <b>{edge_count}</b></div>
      <div class=\"metric\">Depth: <b>{max_depth}</b></div>
      <div class=\"metric\">Root children: <b>{root_children}</b></div>
      <div class=\"metric\">Density: <b>{density}</b></div>
      <div class=\"legend\">
        <div class=\"chip\">Line width = edge score</div>
        <div class=\"chip\">Node radius = node confidence</div>
        <div class=\"chip\">Orange border = high-confidence node</div>
      </div>
    </aside>
    <main>
      <svg id=\"graph\"></svg>
    </main>
  </div>
  <div class=\"hint\">Drag nodes. Scroll to zoom.</div>
  <script src=\"https://cdn.jsdelivr.net/npm/d3@7\"></script>
  <script>
    const data = {data_json};
    const nodes = data.nodes.map(n => ({{...n}}));
    const links = data.edges.map(e => ({{source: e.source, target: e.target, score: e.score, relationship: e.relationship}}));

    const width = window.innerWidth - 340;
    const height = window.innerHeight;
    const svg = d3.select('#graph').attr('viewBox', [0, 0, width, height]);

    const container = svg.append('g');
    svg.call(d3.zoom().scaleExtent([0.25, 3]).on('zoom', (e) => container.attr('transform', e.transform)));

    const sim = d3.forceSimulation(nodes)
      .force('link', d3.forceLink(links).id(d => d.id).distance(d => 120 - (d.score * 40)).strength(0.22))
      .force('charge', d3.forceManyBody().strength(-260))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collide', d3.forceCollide().radius(d => 6 + d.confidence * 12));

    const link = container.append('g')
      .attr('stroke', 'var(--edge)')
      .attr('stroke-opacity', 0.48)
      .selectAll('line')
      .data(links)
      .join('line')
      .attr('stroke-width', d => Math.max(1, d.score * 4));

    const node = container.append('g')
      .selectAll('circle')
      .data(nodes)
      .join('circle')
      .attr('r', d => 5 + (d.confidence * 8))
      .attr('fill', 'var(--node)')
      .attr('stroke', d => d.confidence >= 0.78 ? 'var(--accent)' : '#203a62')
      .attr('stroke-width', d => d.confidence >= 0.78 ? 2.5 : 1.25)
      .call(d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended));

    node.append('title').text(d => `${{d.label}}\n${{d.type}}\nconfidence: ${{d.confidence}}`);

    const label = container.append('g')
      .selectAll('text')
      .data(nodes)
      .join('text')
      .text(d => d.label)
      .attr('font-size', 10)
      .attr('fill', 'var(--text)')
      .attr('dx', 9)
      .attr('dy', 3);

    sim.on('tick', () => {{
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('cx', d => d.x)
        .attr('cy', d => d.y);

      label
        .attr('x', d => d.x)
        .attr('y', d => d.y);
    }});

    function dragstarted(event) {{
      if (!event.active) sim.alphaTarget(0.3).restart();
      event.subject.fx = event.subject.x;
      event.subject.fy = event.subject.y;
    }}

    function dragged(event) {{
      event.subject.fx = event.x;
      event.subject.fy = event.y;
    }}

    function dragended(event) {{
      if (!event.active) sim.alphaTarget(0);
      event.subject.fx = null;
      event.subject.fy = null;
    }}
  </script>
</body>
</html>
"""


def render_html(graph_bundle: dict, out_path: str | Path) -> Path:
    out = Path(out_path)
    metrics = graph_bundle.get("metrics", {})
    html = HTML_TEMPLATE.format(
        title=graph_bundle.get("title", "Node Hierarchy"),
        node_count=len(graph_bundle.get("nodes", [])),
        edge_count=len(graph_bundle.get("edges", [])),
        max_depth=metrics.get("maxDepth", 0),
        root_children=metrics.get("rootChildren", 0),
        density=metrics.get("density", 0),
        data_json=json.dumps(graph_bundle),
    )
    out.write_text(html, encoding="utf-8")
    return out
