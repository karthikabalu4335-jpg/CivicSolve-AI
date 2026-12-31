from flask import Flask, jsonify
from flask_cors import CORS

from routes.problems import problem_bp
from routes.users import user_bp
from database.db import init_db

app = Flask(__name__)
CORS(app)

init_db()

app.register_blueprint(problem_bp, url_prefix="/api/problems")
app.register_blueprint(user_bp, url_prefix="/api/users")


@app.route("/")
def home():
    return jsonify({
        "project": "CivicSolve AI",
        "status": "Backend running successfully!",
        "database": "Connected successfully!"
    })


if __name__ == "__main__":
    app.run(debug=True)