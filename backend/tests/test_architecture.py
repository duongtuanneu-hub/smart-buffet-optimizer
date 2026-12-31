"""Keep the optimizer and its transitive domain dependencies usable without the web stack."""

import ast
import sys
import unittest
from importlib.util import resolve_name
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "smart_buffet"
OPTIMIZER = PACKAGE / "modules/optimizer"
ENGINE = OPTIMIZER / "engine"


def imports(path):
    """Include local imports in functions and TYPE_CHECKING blocks."""
    package = ".".join(path.parent.relative_to(PACKAGE.parent).parts)
    for node in ast.walk(ast.parse(path.read_text("utf-8"))):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom):
            origin = resolve_name("." * node.level + (node.module or ""), package)
            if (
                origin.startswith("smart_buffet")
                and (PACKAGE.parent.joinpath(*origin.split(".")) / "__init__.py").is_file()
            ):
                for alias in node.names:
                    yield node.lineno, origin + "." + alias.name
            else:
                yield node.lineno, origin


class Architecture(unittest.TestCase):
    def test_engine_depends_only_on_pure_modules(self):
        engine = set(ENGINE.rglob("*.py"))
        required = {"eligibility", "portions", "solver", "evaluation", "comparison", "questions"}
        self.assertTrue({ENGINE / "use_cases" / f"{name}.py" for name in required} <= engine)
        self.assertTrue({ENGINE / "domain/policy.py", ENGINE / "domain/profile.py"} <= engine)
        shared = {PACKAGE / "shared" / name for name in ("models.py", "errors.py")}
        packages = [PACKAGE, PACKAGE / "shared", PACKAGE / "modules", OPTIMIZER]
        sources = engine | shared | {root / "__init__.py" for root in packages}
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
        routes = [
            OPTIMIZER / "router.py",
            PACKAGE / "modules/menu/router.py",
            PACKAGE / "modules/profile_qa/router.py",
        ]
        routes.extend((PACKAGE / "api/routes").rglob("*.py"))
        blocked = (
            "sqlite3",
            "_sqlite3",
            "sqlalchemy",
            "smart_buffet.modules.optimizer.engine",
            "smart_buffet.infrastructure",
            "smart_buffet.modules.price_ledger",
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

    def test_optimizer_uses_the_menu_interface_and_never_calls_profile_qa(self):
        for path in OPTIMIZER.rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("smart_buffet.modules.profile_qa"), name)
                    if path.name == "service.py":
                        if name.split(".")[0] in sys.stdlib_module_names:
                            self.assertNotIn(name.split(".")[0], {"sqlite3", "_sqlite3"})
                        elif not name.startswith("smart_buffet.modules.optimizer.engine."):
                            self.assertIn(
                                name,
                                {
                                    "smart_buffet.modules.menu.ports",
                                    "smart_buffet.modules.menu.models",
                                    "smart_buffet.shared.models",
                                    "smart_buffet.shared.errors",
                                },
                            )
        for path in (PACKAGE / "modules/menu").rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("smart_buffet.modules.optimizer"), name)

    def test_verification_cannot_access_profiles_or_storage_implementations(self):
        qa = PACKAGE / "modules/profile_qa"
        for path in qa.rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("smart_buffet.modules.optimizer"), name)
                    if path.name == "service.py":
                        self.assertIn(
                            name,
                            {
                                "__future__",
                                "smart_buffet.modules.menu.ports",
                                "smart_buffet.modules.menu.models",
                                "smart_buffet.shared.models",
                                "smart_buffet.shared.errors",
                            },
                        )
        self.assertTrue((qa / "service.py").is_file())
        for path in (PACKAGE / "modules/menu").rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("smart_buffet.modules.profile_qa"), name)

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
        ledger = PACKAGE / "modules/price_ledger/repository.py"
        backup = PACKAGE / "modules/price_ledger/ledger_backup.py"
        for path in (menu, ledger, backup):
            names = {name for _, name in imports(path)}
            with self.subTest(file=path.name):
                self.assertIn("smart_buffet.core.sqlite", names)
                self.assertIn("smart_buffet.core.migrations", names)
                blocked = (
                    "smart_buffet.modules.price_ledger"
                    if path == menu
                    else "smart_buffet.modules.menu"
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
