from flask import Flask
# from flask_cors import CORS
from app.api.health_check import bp as health_check
from app.api.auth import bp as auth
from app.db.db import init_db

try:
    app = Flask(__name__)
    # CORS(app)

    with app.app_context():
        init_db()

    app.register_blueprint(health_check, url_prefix="/api")
    app.register_blueprint(auth, url_prefix="/api")

    if __name__ == "__main__":
        app.run(debug=True)
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    input("Press Enter to exit...")
