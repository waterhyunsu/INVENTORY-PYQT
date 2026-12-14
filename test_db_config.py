"""Check connection options without contacting MySQL."""
import os
import unittest
from unittest.mock import patch

with patch('pymysql.connect') as at_import:
    import db


class DatabaseConfigTest(unittest.TestCase):
    def test_import_never_opens_a_connection(self):
        at_import.assert_not_called()

    @patch.dict(os.environ, {}, clear=True)
    @patch("db.pymysql.connect")
    def test_missing_password_stops_before_connect(self, connect):
        with self.assertRaisesRegex(RuntimeError, "DELIS_DB_PASSWORD"):
            db.get_connection()
        connect.assert_not_called()

    @patch.dict(os.environ, {
        "DELIS_DB_HOST": "localhost",
        "DELIS_DB_PORT": "3307",
        "DELIS_DB_USER": "demo_user",
        "DELIS_DB_PASSWORD": "test-only",
        "DELIS_DB_NAME": "demo_db",
    }, clear=True)
    @patch("db.pymysql.connect")
    def test_reads_local_connection_settings(self, connect):
        self.assertIs(db.get_connection(), connect.return_value)
        options = connect.call_args.kwargs
        self.assertEqual(options["host"], "localhost")
        self.assertEqual(options["port"], 3307)
        self.assertEqual(options["user"], "demo_user")
        self.assertEqual(options["password"], "test-only")
        self.assertEqual(options["database"], "demo_db")


if __name__ == "__main__":
    unittest.main()
