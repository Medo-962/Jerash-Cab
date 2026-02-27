from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO
from config import Config
from app.models.db import init_db_pool

# Initialize extensions globally
jwt = JWTManager()
socketio = SocketIO(cors_allowed_origins="*")

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize CORS
    CORS(app)

    # Initialize the Database connection pool
    init_db_pool()

    # Initialize JWT
    jwt.init_app(app)

    # Initialize SocketIO
    socketio.init_app(app)

    # Register Blueprints here
    from app.routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')

    from app.routes.ride_routes import ride_bp
    app.register_blueprint(ride_bp, url_prefix='/api/ride')

    from app.routes.user_routes import user_bp
    app.register_blueprint(user_bp, url_prefix='/api/user')

    @app.route('/health', methods=['GET'])
    def health_check():
        return {"status": "healthy"}, 200

    return app
