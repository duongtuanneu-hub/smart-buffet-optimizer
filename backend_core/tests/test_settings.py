import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from app.core.settings import HOST, Settings
from app.shared.errors import ValidationError


class FromEnvironment(unittest.TestCase):
    def test_defaults(self):
        settings = Settings.from_env({})
        self.assertEqual((settings.port, settings.seed_demo), (8000, True))
        self.assertNotIn(Path(__file__).resolve().parents[2], settings.database.parents)

    def test_values(self):
        env = {
            "SMART_BUFFET_DB": "/x/y.sqlite3",
            "SMART_BUFFET_PORT": "8123",
            "SMART_BUFFET_SEED_DEMO": "false",
            "SMART_BUFFET_LOG_LEVEL": "warning",
        }
        expected = Settings(Path("/x/y.sqlite3"), 8123, False, "WARNING")
        self.assertEqual(Settings.from_env(env), expected)

    def test_wrong_values(self):
        for name, value in (
            ("SMART_BUFFET_PORT", "80"),
            ("SMART_BUFFET_PORT", "x"),
            ("SMART_BUFFET_PORT", "²"),
            ("SMART_BUFFET_SEED_DEMO", "maybe"),
            ("SMART_BUFFET_LOG_LEVEL", "loud"),
            ("SMART_BUFFET_LOG_LEVEL", "NOTSET"),
        ):
            with self.subTest(value), self.assertRaises(ValidationError) as caught:
                Settings.from_env({name: value})
            self.assertEqual(caught.exception.field, name)

    def test_the_address_cannot_be_opened_to_the_network(self):
        self.assertEqual(HOST, "127.0.0.1")
        settings = Settings.from_env({"SMART_BUFFET_HOST": "0.0.0.0", "HOST": "0.0.0.0"})
        self.assertFalse(hasattr(settings, "host"))

    def test_the_gateway_socket_needs_a_private_folder(self):
        name = "SMART_BUFFET_GATEWAY_SOCKET"
        self.assertIsNone(Settings.from_env({}).gateway_socket)
        with tempfile.TemporaryDirectory(prefix="s") as text:
            private = Path(text) / "p"
            private.mkdir(mode=0o700)
            good = private / "s"
            self.assertEqual(Settings.from_env({name: str(good)}).gateway_socket, good)
            (private / "used").touch()
            (Path(text) / "link").symlink_to(private)
            wrong = {
                "empty": "",
                "relative": "p/s",
                "upwards": f"{private}/../p/s",
                "no folder": f"{text}/none/s",
                "a link": f"{text}/link/s",
                "in a file": f"{private}/used/s",
                "already there": f"{private}/used",
                "too long": f"{private}/{'s' * 100}",
            }
            for mode in (0o755, 0o750, 0o701, 0o500):
                folder = Path(text) / oct(mode)
                folder.mkdir()
                folder.chmod(mode)
                wrong[oct(mode)] = f"{folder}/s"
            for reason, value in wrong.items():
                with self.subTest(reason), self.assertRaises(ValidationError) as caught:
                    Settings.from_env({name: value})
                self.assertEqual(caught.exception.field, name)
            with (
                self.subTest("of somebody else"),
                mock.patch("app.core.settings.os.getuid", return_value=os.getuid() + 1),
                self.assertRaises(ValidationError),
            ):
                Settings.from_env({name: str(good)})

    def test_serve_listens_on_the_port_or_on_the_socket_never_both(self):
        try:
            import uvicorn
        except ModuleNotFoundError:
            if "CI" in os.environ:
                raise
            self.skipTest("needs: pip install -e '.[api,dev]'")
        from app.cli import _serve

        with tempfile.TemporaryDirectory(prefix="s") as folder:
            socket = f"{folder}/s"
            database = {"SMART_BUFFET_DB": f"{folder}/d.sqlite3"}
            for extra, expected in (
                ({}, {"host": "127.0.0.1", "port": 8000}),
                ({"SMART_BUFFET_GATEWAY_SOCKET": socket}, {"uds": socket}),
            ):
                with (
                    self.subTest(expected),
                    mock.patch.dict(os.environ, database | extra),
                    mock.patch.object(uvicorn, "run") as run,
                    contextlib.redirect_stdout(io.StringIO()),
                ):
                    _serve()
                    options = run.call_args.kwargs
                    for name in ("host", "port", "uds", "fd"):
                        self.assertEqual(options.get(name), expected.get(name))
                    for name in ("proxy_headers", "access_log", "server_header"):
                        self.assertIs(options[name], False)
                    self.assertIsNone(options["log_config"])

    def test_serve_is_a_command(self):
        from app.cli import build_parser

        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(build_parser().parse_args(["serve"]).command, "serve")
            with self.assertRaises(SystemExit):
                build_parser().parse_args(["serve", "--host", "0.0.0.0"])


if __name__ == "__main__":
    unittest.main()
