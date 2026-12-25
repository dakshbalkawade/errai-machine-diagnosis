import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app as machine_app


class MachineApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test_machines.db"
        connection = sqlite3.connect(self.database_path)
        connection.execute('''
            CREATE TABLE machines (
                UDI INTEGER PRIMARY KEY,
                "Product ID" TEXT,
                Type TEXT,
                "Air temperature [K]" REAL,
                "Process temperature [K]" REAL,
                "Rotational speed [rpm]" REAL,
                "Torque [Nm]" REAL,
                "Tool wear [min]" REAL,
                "Machine failure" INTEGER,
                TWF INTEGER,
                HDF INTEGER,
                PWF INTEGER,
                OSF INTEGER,
                RNF INTEGER
            )
        ''')
        connection.executemany('''
            INSERT INTO machines VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', [
            (1, "L1", "L", 298.9, 309.1, 2861, 4.6, 143, 1, 0, 0, 1, 0, 0),
            (2, "M2", "M", 300.0, 308.0, 1300, 50.0, 230, 1, 1, 1, 0, 0, 0),
            # Deliberately inconsistent parent flag: RNF label is set but Machine failure is 0.
            (3, "H3", "H", 300.0, 310.0, 1500, 30.0, 100, 0, 0, 0, 0, 0, 1),
            (4, "L4", "L", 300.0, 310.0, 1500, 30.0, 100, 0, 0, 0, 0, 0, 0),
        ])
        connection.commit()
        connection.close()

        self.db_patch = patch.object(machine_app, "DB_FILE", self.database_path)
        self.db_patch.start()
        machine_app.app.config["TESTING"] = True
        self.client = machine_app.app.test_client()

    def tearDown(self):
        self.db_patch.stop()
        self.temp_dir.cleanup()

    def test_all_failures_endpoint(self):
        response = self.client.get("/api/failures")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["count"], 2)

    def test_hdf_filter(self):
        response = self.client.get("/api/failures?type=HDF")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([row["UDI"] for row in response.get_json()["failures"]], [2])

    def test_rnf_filter_keeps_parent_label_inconsistency_visible(self):
        response = self.client.get("/api/failures?type=RNF")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([row["UDI"] for row in response.get_json()["failures"]], [3])

    def test_invalid_failure_filter(self):
        response = self.client.get("/api/failures?type=UNKNOWN")
        self.assertEqual(response.status_code, 400)

    def test_search_can_fetch_a_non_failure_machine(self):
        response = self.client.get("/api/diagnosis/4")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["machine"]["UDI"], 4)

    def test_unknown_udi_returns_not_found(self):
        response = self.client.get("/api/diagnosis/999")
        self.assertEqual(response.status_code, 404)

    def test_non_numeric_udi_returns_bad_request(self):
        response = self.client.get("/api/diagnosis/abc")
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
