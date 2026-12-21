import tempfile
import unittest
from pathlib import Path

from database.performance import DEFAULT_DB_PATH, PerformanceStore


SAMPLE_STATS = {
    "average_response_time": 1.25,
    "success_count": 7,
    "failure_count": 2,
    "consecutive_failures": 1
}


class PerformanceStoreTests(unittest.TestCase):

    def make_memory_store(self):

        store = PerformanceStore(":memory:")
        self.addCleanup(store.close)

        return store

    def test_default_path_is_the_real_database_file(self):

        # Only checks the constant. It never connects to that file.
        self.assertEqual(DEFAULT_DB_PATH.name, "jarvis_memory.db")
        self.assertEqual(DEFAULT_DB_PATH.parent.name, "database")

    def test_db_path_argument_is_used(self):

        store = self.make_memory_store()

        self.assertEqual(store.db_path, ":memory:")

    def test_unknown_provider_loads_as_none(self):

        store = self.make_memory_store()

        self.assertIsNone(store.load_stats("Nobody"))

    def test_save_then_load_round_trip(self):

        store = self.make_memory_store()

        store.save_stats("Gemini AI", SAMPLE_STATS)

        self.assertEqual(store.load_stats("Gemini AI"), SAMPLE_STATS)

    def test_saving_twice_updates_instead_of_duplicating(self):

        store = self.make_memory_store()

        store.save_stats("Gemini AI", SAMPLE_STATS)

        updated = dict(SAMPLE_STATS, success_count=8)
        store.save_stats("Gemini AI", updated)

        self.assertEqual(store.load_stats("Gemini AI"), updated)

        count = store.connection.execute(
            "SELECT COUNT(*) FROM provider_performance"
        ).fetchone()[0]

        self.assertEqual(count, 1)

    def test_two_memory_stores_are_independent(self):

        first = self.make_memory_store()
        second = self.make_memory_store()

        first.save_stats("Gemini AI", SAMPLE_STATS)

        self.assertIsNone(second.load_stats("Gemini AI"))

    def test_temporary_file_database_persists_between_connections(self):

        folder = self.enterContext(tempfile.TemporaryDirectory())
        path = Path(folder) / "temporary_test.db"

        first = PerformanceStore(path)
        first.save_stats("Gemini AI", SAMPLE_STATS)
        first.close()

        second = PerformanceStore(path)
        self.addCleanup(second.close)

        self.assertEqual(second.load_stats("Gemini AI"), SAMPLE_STATS)


if __name__ == "__main__":
    unittest.main()
