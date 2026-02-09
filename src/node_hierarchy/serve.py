from __future__ import annotations


def main() -> None:
    try:
        import uvicorn
    except Exception as exc:  # pragma: no cover
        raise SystemExit("uvicorn is required. Install with: pip install -e .[api]") from exc

    uvicorn.run("node_hierarchy.api:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
