import json
import tempfile
import unittest
from pathlib import Path

from save_io import write_json_atomic


class AtomicJsonWriteTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.directory = Path(self.temp_dir.name)
        self.path = self.directory / "profile.json"

    def test_write_replaces_existing_json_and_round_trips(self):
        self.path.write_text('{"tokens": 10}', encoding="utf-8")

        write_json_atomic(str(self.path), {"tokens": 17, "tickets": 4}, indent=2)

        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), {"tokens": 17, "tickets": 4})
        self.assertEqual(sorted(path.name for path in self.directory.iterdir()), ["profile.json"])

    def test_serialization_failure_keeps_previous_file_and_cleans_temporary_file(self):
        original = {"tokens": 10}
        self.path.write_text(json.dumps(original), encoding="utf-8")

        with self.assertRaises(TypeError):
            write_json_atomic(str(self.path), {"tokens": object()})

        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8")), original)
        self.assertEqual(sorted(path.name for path in self.directory.iterdir()), ["profile.json"])


if __name__ == "__main__":
    unittest.main()
