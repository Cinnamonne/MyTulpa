import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from services import database_sqlite


class TestDatabase(unittest.TestCase):

    def setUp(self):
        # Tymczasowa baza danych do testowania
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)

        db_patch = patch.object(
            database,
            "DB_PATH",
            Path(temp.name) / "test.db"
        )

        db_patch.start()
        self.addCleanup(db_patch.stop)

        database.init_db()

    def test_initial_xp(self):
        profile = database.get_user_profile()
        self.assertEqual(profile["experience_points"], 0)

    def test_challenge_xp(self):
        database.complete_challenge("test", 5)
        profile = database.get_user_profile()

        self.assertEqual(profile["experience_points"], 5)

    def test_duplicate_challenge(self):
        database.complete_challenge("test", 5)
        database.complete_challenge("test", 5)

        profile = database.get_user_profile()
        self.assertEqual(profile["experience_points"], 5)

    def test_reflection(self):
        database.save_reflection(
            "test_source",
            "Rozwój",
            "Test",
            "Moja refleksja"
        )

        self.assertEqual(
            database.get_reflection("test_source"),
            "Moja refleksja"
        )

    def test_duplicate_reflection_xp(self):
        database.save_reflection(
            "test_source", "Rozwój", "Test", "Pierwszy wpis"
        )

        database.save_reflection(
            "test_source", "Rozwój", "Test", "Zmieniony wpis"
        )

        profile = database.get_user_profile()
        self.assertEqual(profile["experience_points"], 10)


if __name__ == "__main__":
    unittest.main()