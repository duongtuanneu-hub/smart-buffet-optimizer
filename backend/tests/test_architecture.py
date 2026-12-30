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
                "smart_buffet.modules",
                "smart_buffet.modules.menu",
                "smart_buffet.core",
                "smart_buffet.shared",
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
        shared = {PACKAGE / "shared" / name for name in ("models.py", "errors.py")}
        sources = engine | shared | {PACKAGE / "__init__.py", PACKAGE / "shared/__init__.py"}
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
        menu_router = PACKAGE / "modules/menu/router.py"
        self.assertTrue(menu_router.is_file())
        routes.append(menu_router)
        blocked = (
            "sqlite3",
            "_sqlite3",
            "sqlalchemy",
            "smart_buffet.engine",
            "smart_buffet.infrastructure",
            "smart_buffet.core",
            "smart_buffet.modules.menu.repository",
            "smart_buffet.modules.menu.ports",
            "smart_buffet.modules.menu.memory",
            "smart_buffet.modules.menu.csv_menu",
            "smart_buffet.modules.menu.json_catalog",
        )
        for path in routes:
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(
                        any(name == m or name.startswith(m + ".") for m in blocked), name
                    )

    def test_menu_service_and_domain_use_only_pure_dependencies(self):
        menu = PACKAGE / "modules/menu"
        pure = {"service", "models", "ports", "csv_menu", "seeding", "limits"}
        allowed = {"smart_buffet.modules.menu." + name for name in pure}
        allowed.update({"smart_buffet.shared.models", "smart_buffet.shared.errors"})
        for path in [
            *(menu / f"{name}.py" for name in sorted(pure)),
            menu / "__init__.py",
            menu.parent / "__init__.py",
        ]:
            for line, name in imports(path):
                root = name.split(".")[0]
                if root in sys.stdlib_module_names and root not in {"sqlite3", "_sqlite3"}:
                    continue
                with self.subTest(file=path.name, line=line):
                    self.assertIn(name, allowed)

    def test_stores_share_sqlite_helpers_without_importing_each_other(self):
        menu = PACKAGE / "modules/menu/repository.py"
        ledger = PACKAGE / "infrastructure/sqlite_ledger.py"
        backup = PACKAGE / "infrastructure/ledger_backup.py"
        for path in (menu, ledger, backup):
            names = {name for _, name in imports(path)}
            with self.subTest(file=path.name):
                self.assertIn("smart_buffet.core.sqlite", names)
                self.assertIn("smart_buffet.core.migrations", names)
                blocked = (
                    "smart_buffet.infrastructure" if path == menu else "smart_buffet.modules.menu"
                )
                self.assertFalse(any(name.startswith(blocked) for name in names))
        for path in (PACKAGE / "core").glob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertTrue(
                        name.split(".")[0] in sys.stdlib_module_names
                        or name == "smart_buffet.shared.errors",
                        name,
                    )
