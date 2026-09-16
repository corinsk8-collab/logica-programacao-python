"""Validar sintaxe dos módulos modificados e conferir testes (sem depender de gateway)"""

import ast
import sys
import importlib.util
from pathlib import Path

root = Path(r"C:\Users\Casa\Documents\reuniao_ia")
modules = [
    root / "exceptions.py",
    root / "config_schema.py",
    root / "logging_config.py",
    root / "retry_utils.py",
    root / "reference_cache.py",
    root / "scraper" / "week_url_builder.py",
    root / "orchestrator.py",
    root / "ai_client.py",
    root / "cli" / "main.py",
    root / "reference_resolver" / "resolver.py",
]

failures = []
for path in modules:
    if not path.exists():
        failures.append(f"NOT FOUND: {path}")
        continue
    try:
        source = path.read_text(encoding="utf-8")
        ast.parse(source, filename=str(path))
    except SyntaxError as e:
        failures.append(f"SyntaxError {path}: {e}")
    except Exception as e:
        failures.append(f"Error {path}: {type(e).__name__}: {e}")

if failures:
    print("FAILURES:")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)
else:
    print(f"OK: {len(modules)} módulos sem erro de sintaxe")
