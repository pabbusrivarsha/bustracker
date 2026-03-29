from flask import Flask
from config import Config
from database import init_db
from auth import auth_bp
from trip import trip_bp
from gps import gps_bp
from alerts import alerts_bp

app = Flask(__name__)
app.config.from_object(Config)

app.register_blueprint(auth_bp)
app.register_blueprint(trip_bp)
app.register_blueprint(gps_bp)
app.register_blueprint(alerts_bp)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
