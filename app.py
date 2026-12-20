
from flask import Flask, render_template, jsonify
from backend.routes import api
from backend.database import initialize_database

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static"
)

# Register backend API routes
app.register_blueprint(api)


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# LIVE MONITORING PAGE
@app.route("/monitoring")
def monitoring():
    return render_template("monitoring.html")


# DASHBOARD PAGE
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# HEALTH CHECK
@app.route("/health")
@app.route("/api/health")
def health():
    return jsonify({
        "project": "RoadResQ",
        "message": "Smart Accident Detection and Emergency Response System",
        "status": "Backend running"
    })


# NOT FOUND
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Page or API endpoint not found"
    }), 404


# INTERNAL SERVER ERROR
@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "error": "Internal server error"
    }), 500


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True, host="0.0.0.0", port=5000)
