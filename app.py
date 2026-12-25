import sqlite3
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from diagnosis import diagnose_machine

app = Flask(__name__)

DB_FILE = Path(__file__).parent / "machines.db"

FAILURE_TYPES = {"TWF", "HDF", "PWF", "OSF", "RNF"}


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
    """List machine failures, optionally filtered by a dataset failure label."""

    selected_type = request.args.get("type", "ALL").strip().upper()

    if selected_type != "ALL" and selected_type not in FAILURE_TYPES:
        return jsonify({
            "error": "Invalid failure type. Use ALL, TWF, HDF, PWF, OSF or RNF."
        }), 400

    connection = None

    try:
        connection = get_database()

        total_failures = connection.execute(
            'SELECT COUNT(*) FROM machines WHERE "Machine failure" = 1'
        ).fetchone()[0]

        if selected_type == "ALL":
            query = '''
                SELECT *
                FROM machines
                WHERE "Machine failure" = 1
                ORDER BY UDI
            '''
            rows = connection.execute(query).fetchall()
        else:
            # Filter by the selected label itself. This also keeps visible
            # records where a failure-type label conflicts with the parent
            # "Machine failure" column, so data inconsistencies are not hidden.
            query = f'''
                SELECT *
                FROM machines
                WHERE "{selected_type}" = 1
                ORDER BY UDI
            '''
            rows = connection.execute(query).fetchall()

        return jsonify({
            "count": len(rows),
            "total_failures": total_failures,
            "selected_type": selected_type,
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
    """Fetch a machine by UDI and generate its rule-based diagnosis."""

    try:
        machine_id = int(udi)
        if machine_id <= 0:
            return jsonify({"error": "Machine ID must be positive."}), 400
    except ValueError:
        return jsonify({"error": "Invalid machine ID."}), 400

    connection = None

    try:
        connection = get_database()
        row = connection.execute(
            "SELECT * FROM machines WHERE UDI = ?",
            (machine_id,)
        ).fetchone()

        if row is None:
            return jsonify({
                "error": f"Machine ID {machine_id} not found."
            }), 404

        machine = dict(row)
        result = diagnose_machine(machine)

        recorded_labels = [
            label for label in ["TWF", "HDF", "PWF", "OSF", "RNF"]
            if machine[label] == 1
        ]

        return jsonify({
            "machine": machine,
            "recorded_failure_labels": recorded_labels,
            "diagnosis": result
        }), 200

    except FileNotFoundError:
        return jsonify({"error": "Database file not found."}), 500
    except sqlite3.Error:
        app.logger.exception("Database query failed.")
        return jsonify({"error": "Database query failed."}), 500
    except ValueError as error:
        return jsonify({"error": str(error)}), 422
    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
