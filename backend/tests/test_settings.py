import contextlib
import io
import unittest
from pathlib import Path

from smart_buffet.domain.errors import ValidationError
from smart_buffet.settings import HOST, Settings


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

    def test_serve_is_a_command(self):
        from smart_buffet.cli import build_parser

        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(build_parser().parse_args(["serve"]).command, "serve")
            with self.assertRaises(SystemExit):
                build_parser().parse_args(["serve", "--host", "0.0.0.0"])


if __name__ == "__main__":
    unittest.main()
