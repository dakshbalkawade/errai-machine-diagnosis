
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template
from diagnosis import diagnose_machine

app = Flask(__name__)

DB_FILE = Path(__file__).parent / "machines.db"


def get_database():
    """Connect to the SQLite database."""

    if not DB_FILE.exists():
        raise FileNotFoundError("Database file not found.")

    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row

    return connection


@app.route("/")
def home():
    """Display the homepage."""
    return render_template("index.html")


@app.route("/api/failures", methods=["GET"])
def list_failures():
    """Return all machines marked as failed."""

    connection = None

    try:
        connection = get_database()

        rows = connection.execute("""
            SELECT *
            FROM machines
            WHERE "Machine failure" = 1
            ORDER BY UDI
        """).fetchall()

        return jsonify({
            "count": len(rows),
            "failures": [dict(row) for row in rows]
        }), 200

    except (sqlite3.Error, FileNotFoundError):
        app.logger.exception("Unable to retrieve failures.")

        return jsonify({
            "error": "Unable to retrieve machine failures."
        }), 500

    finally:
        if connection:
            connection.close()


@app.route("/api/diagnosis/<udi>", methods=["GET"])
def get_diagnosis(udi):
    """Fetch a machine and generate its diagnosis."""

    try:
        machine_id = int(udi)

        if machine_id <= 0:
            return jsonify({
                "error": "Machine ID must be positive."
            }), 400

    except ValueError:
        return jsonify({
            "error": "Invalid machine ID."
        }), 400

    connection = None

    try:
        connection = get_database()

        row = connection.execute("""
            SELECT *
            FROM machines
            WHERE UDI = ?
        """, (machine_id,)).fetchone()

        if row is None:
            return jsonify({
                "error": f"Machine ID {machine_id} not found."
            }), 404

        machine = dict(row)

        result = diagnose_machine(machine)

        recorded_labels = [
            label
            for label in ["TWF", "HDF", "PWF", "OSF", "RNF"]
            if machine[label] == 1
        ]

        return jsonify({
            "machine": machine,
            "recorded_failure_labels": recorded_labels,
            "diagnosis": result
        }), 200

    except FileNotFoundError:
        return jsonify({
            "error": "Database file not found."
        }), 500

    except sqlite3.Error:
        app.logger.exception("Database query failed.")

        return jsonify({
            "error": "Database query failed."
        }), 500

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 422

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
