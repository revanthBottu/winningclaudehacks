from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from reddit_client import search_reddit
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET"])
def root():
    return jsonify({"message": "Reddit Evidence Analyzer API"})

@app.route("/reddit/search", methods=["GET"])
def reddit_search():
    query = request.args.get("query")

    if not query or len(query) < 1:
        return jsonify({"error": "Missing or invalid 'query' parameter"}), 400

    try:
        results = search_reddit(query)
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(port=8000, debug=True)
