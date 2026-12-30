"""Keep the optimizer and its transitive domain dependencies usable without the web stack."""

import ast
import sys
import unittest
from importlib.util import resolve_name
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "smart_buffet"


def imports(path):
    """Include local imports in functions and TYPE_CHECKING blocks."""
    package = ".".join(path.parent.relative_to(PACKAGE.parent).parts)
    for node in ast.walk(ast.parse(path.read_text("utf-8"))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            origin = resolve_name("." * node.level + (node.module or ""), package)
            if origin in {
                "smart_buffet",
                "smart_buffet.domain",
                "smart_buffet.engine",
                "smart_buffet.infrastructure",
            }:
                for alias in node.names:
                    yield node.lineno, origin + "." + alias.name
            else:
                yield node.lineno, origin


class Architecture(unittest.TestCase):
    def test_engine_depends_only_on_pure_modules(self):
        engine = set((PACKAGE / "engine").rglob("*.py"))
        self.assertTrue(
            engine - {PACKAGE / "engine/__init__.py"}, "Update the engine root when moving it"
        )
        domain = {PACKAGE / "domain" / name for name in ("models.py", "errors.py")}
        sources = engine | domain | {PACKAGE / "__init__.py", PACKAGE / "domain/__init__.py"}
        allowed = {
            ".".join(path.relative_to(PACKAGE.parent).with_suffix("").parts) for path in sources
        }
        for path in sorted(sources):
            for line, name in imports(path):
                root = name.split(".")[0]
                if root in sys.stdlib_module_names and root not in {"sqlite3", "_sqlite3"}:
                    continue
                with self.subTest(file=path.name, line=line):
                    self.assertIn(name, allowed, f"Unexpected dependency: {name}")

    def test_routes_do_not_import_database_drivers_or_optimizer(self):
        routes = list((PACKAGE / "api/routes").rglob("*.py"))
        self.assertTrue(
            any(p.name != "__init__.py" for p in routes), "Update the router roots when moving them"
        )
        blocked = (
            "sqlite3",
            "_sqlite3",
            "sqlalchemy",
            "smart_buffet.engine",
            "smart_buffet.infrastructure.sqlite",
            "smart_buffet.infrastructure.sqlite_ledger",
        )
        for path in routes:
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(
                        any(name == m or name.startswith(m + ".") for m in blocked), name
                    )
