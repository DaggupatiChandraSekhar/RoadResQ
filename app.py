from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <h1>🚨 RoadResQ</h1>
    <h2>Smart Accident Detection and Emergency Response System</h2>
    <p>Our server is running successfully!</p>
    <p>Theme 3: Emergency Care that Saves Crash Victims</p>
    """


if __name__ == "__main__":
    app.run(debug=True)