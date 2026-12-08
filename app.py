from flask import Flask, jsonify, render_template, request

from algorithms.bankers import bankers_safety
from algorithms.cpu_scheduling import schedule
from algorithms.page_replacement import page_replacement

app = Flask(__name__)


def json_error(message, status=400):
    return jsonify({"error": message}), status


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/scheduling", methods=["POST"])
def scheduling():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return json_error("Request body must be a JSON object.")
    try:
        return jsonify(schedule(
            data.get("algorithm"),
            data.get("processes"),
            data.get("quantum"),
        ))
    except (ValueError, AttributeError, TypeError) as exc:
        return json_error(str(exc))


@app.route("/api/page-replacement", methods=["POST"])
def memory():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return json_error("Request body must be a JSON object.")
    try:
        return jsonify(page_replacement(
            data.get("reference_string"),
            data.get("frame_count"),
            data.get("algorithm"),
        ))
    except (ValueError, AttributeError, TypeError) as exc:
        return json_error(str(exc))


@app.route("/api/bankers", methods=["POST"])
def bankers():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return json_error("Request body must be a JSON object.")
    try:
        return jsonify(bankers_safety(
            data.get("available"),
            data.get("allocation"),
            data.get("maximum"),
        ))
    except (ValueError, AttributeError, TypeError) as exc:
        return json_error(str(exc))


if __name__ == "__main__":
    app.run(debug=True)
