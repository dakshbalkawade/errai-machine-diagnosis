
import unittest
import math

from diagnosis import diagnose_machine


def make_reading():
    """Create a normal machine reading for testing."""

    return {
        "Type": "L",
        "Air temperature [K]": 300.0,
        "Process temperature [K]": 310.0,
        "Rotational speed [rpm]": 1500.0,
        "Torque [Nm]": 40.0,
        "Tool wear [min]": 100.0
    }


def get_cause_codes(result):
    """Return the confirmed failure codes."""

    return {
        cause["code"]
        for cause in result["causes"]
    }


class DiagnosisTests(unittest.TestCase):

    def test_normal_reading(self):
        reading = make_reading()

        result = diagnose_machine(reading)

        self.assertEqual(result["status"], "unknown")
        self.assertEqual(get_cause_codes(result), set())

    def test_hdf_detection(self):
        reading = make_reading()
        reading.update({
            "Process temperature [K]": 308.5,
            "Rotational speed [rpm]": 1379
        })

        result = diagnose_machine(reading)

        self.assertIn("HDF", get_cause_codes(result))

    def test_hdf_exact_temperature_limit(self):
        reading = make_reading()
        reading.update({
            "Process temperature [K]": 308.6,
            "Rotational speed [rpm]": 1379
        })

        result = diagnose_machine(reading)

        self.assertNotIn("HDF", get_cause_codes(result))

    def test_hdf_exact_speed_limit(self):
        reading = make_reading()
        reading.update({
            "Process temperature [K]": 308.0,
            "Rotational speed [rpm]": 1380
        })

        result = diagnose_machine(reading)

        self.assertNotIn("HDF", get_cause_codes(result))

    def test_pwf_below_minimum(self):
        reading = make_reading()
        reading.update({
            "Rotational speed [rpm]": 1000,
            "Torque [Nm]": 10,
            "Tool wear [min]": 0
        })

        result = diagnose_machine(reading)

        self.assertIn("PWF", get_cause_codes(result))

    def test_pwf_exactly_3500_watts(self):
        reading = make_reading()
        reading.update({
            "Rotational speed [rpm]": 60,
            "Torque [Nm]": 3500 / (2 * math.pi),
            "Tool wear [min]": 0
        })

        result = diagnose_machine(reading)

        self.assertNotIn("PWF", get_cause_codes(result))

    def test_pwf_exactly_9000_watts(self):
        reading = make_reading()
        reading.update({
            "Rotational speed [rpm]": 60,
            "Torque [Nm]": 9000 / (2 * math.pi),
            "Tool wear [min]": 0
        })

        result = diagnose_machine(reading)

        self.assertNotIn("PWF", get_cause_codes(result))

    def test_pwf_above_maximum(self):
        reading = make_reading()
        reading.update({
            "Rotational speed [rpm]": 1000,
            "Torque [Nm]": 100,
            "Tool wear [min]": 0
        })

        result = diagnose_machine(reading)

        self.assertIn("PWF", get_cause_codes(result))

    def test_osf_exact_product_limits(self):

        limits = {
            "L": 11000,
            "M": 12000,
            "H": 13000
        }

        for product_type, limit in limits.items():

            with self.subTest(product_type=product_type):

                reading = make_reading()
                reading.update({
                    "Type": product_type,
                    "Rotational speed [rpm]": 500,
                    "Torque [Nm]": limit / 100,
                    "Tool wear [min]": 100
                })

                result = diagnose_machine(reading)

                self.assertNotIn(
                    "OSF",
                    get_cause_codes(result)
                )

    def test_osf_above_limit(self):
        reading = make_reading()
        reading.update({
            "Rotational speed [rpm]": 500,
            "Torque [Nm]": 110.01,
            "Tool wear [min]": 100
        })

        result = diagnose_machine(reading)

        self.assertIn("OSF", get_cause_codes(result))

    def test_twf_is_possible_not_confirmed(self):
        reading = make_reading()
        reading["Tool wear [min]"] = 220

        result = diagnose_machine(reading)

        possible_codes = {
            cause["code"]
            for cause in result["possible_causes"]
        }

        self.assertIn("TWF", possible_codes)
        self.assertNotIn("TWF", get_cause_codes(result))

    def test_missing_field(self):
        reading = make_reading()
        del reading["Type"]

        with self.assertRaises(ValueError):
            diagnose_machine(reading)

    def test_invalid_product_type(self):
        reading = make_reading()
        reading["Type"] = "X"

        with self.assertRaises(ValueError):
            diagnose_machine(reading)

    def test_non_numeric_reading(self):
        reading = make_reading()
        reading["Torque [Nm]"] = "invalid"

        with self.assertRaises(ValueError):
            diagnose_machine(reading)

    def test_negative_reading(self):
        reading = make_reading()
        reading["Rotational speed [rpm]"] = -100

        with self.assertRaises(ValueError):
            diagnose_machine(reading)

    def test_non_finite_reading(self):
        reading = make_reading()
        reading["Torque [Nm]"] = float("nan")

        with self.assertRaises(ValueError):
            diagnose_machine(reading)


if __name__ == "__main__":
    unittest.main(verbosity=2)
