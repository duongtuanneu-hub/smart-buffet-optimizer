"""Keep the optimizer and its transitive domain dependencies usable without the web stack."""

import ast
import subprocess
import sys
import unittest
from importlib.util import resolve_name
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "app"
OPTIMIZER = PACKAGE / "modules/optimizer"
ENGINE = OPTIMIZER / "engine"
STORAGE = {"sqlite", "migrations"}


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
                origin.split(".")[0] == PACKAGE.name
                and (PACKAGE.parent.joinpath(*origin.split(".")) / "__init__.py").is_file()
            ):
                for alias in node.names:
                    yield node.lineno, origin + "." + alias.name
            else:
                yield node.lineno, origin


def python_files(folder):
    """By path inside the folder, so that a file deeper down cannot hide one of the same name."""
    return {
        path.relative_to(folder).with_suffix("").as_posix(): path for path in folder.rglob("*.py")
    }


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
        routes = sorted((PACKAGE / "modules").rglob("router.py"))
        self.assertEqual({path.parent.name for path in routes}, {"menu", "optimizer", "profile_qa"})
        blocked = (
            "sqlite3",
            "_sqlite3",
            "sqlalchemy",
            "app.main",
            "app.modules.optimizer.engine",
            "app.modules.price_ledger",
            "app.modules.menu.repository",
            "app.modules.menu.ports",
            "app.modules.menu.memory",
            "app.modules.menu.csv_menu",
            "app.modules.menu.json_catalog",
        )
        for path in routes:
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(
                        any(name == m or name.startswith(m + ".") for m in blocked), name
                    )
                    if name.startswith("app.core"):
                        self.assertTrue(name.startswith("app.core.dependencies"), name)

    def test_optimizer_uses_the_menu_interface_and_never_calls_profile_qa(self):
        for path in OPTIMIZER.rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("app.modules.profile_qa"), name)
                    if path.name == "service.py":
                        if name.split(".")[0] in sys.stdlib_module_names:
                            self.assertNotIn(name.split(".")[0], {"sqlite3", "_sqlite3"})
                        elif not name.startswith("app.modules.optimizer.engine."):
                            self.assertIn(
                                name,
                                {
                                    "app.modules.menu.ports",
                                    "app.modules.menu.models",
                                    "app.shared.models",
                                    "app.shared.errors",
                                },
                            )
        for path in (PACKAGE / "modules/menu").rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("app.modules.optimizer"), name)

    def test_verification_cannot_access_profiles_or_storage_implementations(self):
        qa = PACKAGE / "modules/profile_qa"
        for path in qa.rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("app.modules.optimizer"), name)
                    if path.name == "service.py":
                        self.assertIn(
                            name,
                            {
                                "__future__",
                                "app.modules.menu.ports",
                                "app.modules.menu.models",
                                "app.shared.models",
                                "app.shared.errors",
                            },
                        )
        self.assertTrue((qa / "service.py").is_file())
        for path in (PACKAGE / "modules/menu").rglob("*.py"):
            for line, name in imports(path):
                with self.subTest(file=path.name, line=line):
                    self.assertFalse(name.startswith("app.modules.profile_qa"), name)

    def test_menu_service_and_domain_use_only_pure_dependencies(self):
        menu = PACKAGE / "modules/menu"
        pure = {"service", "models", "ports", "csv_menu", "seeding", "limits"}
        allowed = {"app.modules.menu." + name for name in pure}
        allowed.update({"app.shared.models", "app.shared.errors"})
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
                self.assertIn("app.core.sqlite", names)
                self.assertIn("app.core.migrations", names)
                blocked = "app.modules.price_ledger" if path == menu else "app.modules.menu"
                self.assertFalse(any(name.startswith(blocked) for name in names))

    def test_each_part_of_core_has_a_fixed_list_of_dependencies(self):
        web = {"fastapi", "starlette"}
        allowed = {
            "__init__": set(),
            "sqlite": {"app.shared.errors"},
            "migrations": {"app.shared.errors"},
            "settings": {"app.shared.errors"},
            "website": web,
            "guard": web | {"app.core.http_errors"},
            "http_errors": web
            | {"app.modules.menu.service", "app.shared.errors", "app.shared.schema"},
            "dependencies": web
            | {"app.modules.menu.ports", "app.modules.menu.service", "app.shared.schema"},
        }
        files = python_files(PACKAGE / "core")
        self.assertEqual(files.keys(), allowed.keys())
        for part, path in files.items():
            for line, name in imports(path):
                root = name.split(".")[0]
                drivers = {"sqlite3", "_sqlite3"} - ({"sqlite3"} if part in STORAGE else set())
                if root in sys.stdlib_module_names and root not in drivers:
                    continue
                with self.subTest(file=path.name, line=line):
                    self.assertIn(name if root == "app" else root, allowed[part])

    def test_only_the_command_line_imports_the_web_application(self):
        for path in PACKAGE.rglob("*.py"):
            if path != PACKAGE / "cli.py":
                for line, name in imports(path):
                    with self.subTest(file=path.name, line=line):
                        self.assertFalse(name.startswith("app.main"), name)

    def test_the_former_name_only_forwards_the_two_commands(self):
        former = python_files(PACKAGE.parent / "smart_buffet")
        found = {part: {name for _, name in imports(path)} for part, path in former.items()}
        expected = {
            "__init__": set(),
            "__main__": {"sys", "app.cli"},
            "ledger_cli": {"sys", "app.ledger_cli"},
        }
        self.assertEqual(found, expected)
        for command in ([], [".ledger_cli"]):
            answers = [
                subprocess.run(
                    [sys.executable, "-m", "".join([package, *command]), "--help"],
                    cwd=PACKAGE.parent,
                    capture_output=True,
                    check=True,
                    timeout=60,
                ).stdout
                for package in ("app", "smart_buffet")
            ]
            with self.subTest(command=command):
                self.assertIn(b"usage: ", answers[0])
                self.assertEqual(*answers)
