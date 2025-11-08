from flask import Flask, jsonify
from flask_socketio import SocketIO
from config import config
from models.user import db

# Import des services
from services.database_service import DatabaseService
from services.websocket.socket_manager import SocketManager  

app = Flask(__name__)
app.config.from_object(config)

# Initialiser la base de données
db.init_app(app)

# Configuration SocketIO
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode=config.SOCKETIO_ASYNC_MODE,
    logger=app.config['DEBUG'],
    engineio_logger=app.config['DEBUG']
)

# Importer et enregistrer les routes
from routes.auth import auth_bp
from routes.deliveries import deliveries_bp
from routes.notifications import notifications_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(deliveries_bp, url_prefix='/api/deliveries')
app.register_blueprint(notifications_bp, url_prefix='/api/notifications')

# Initialiser WebSocket 
socket_manager = SocketManager(socketio)
socket_manager.initialize_handlers()

@app.route('/')
def index():
    return jsonify({
        "message": "SuiviXpress API", 
        "status": "running",
        "version": "1.0"
    })

@app.route('/api/status')
def status():
    try:
        db.session.execute('SELECT 1')
        db_status = "connected"
    except:
        db_status = "disconnected"
    
    return jsonify({
        "database": db_status,
        "websocket": "ready"
    })

def initialize_application():
    """Initialise l'application au démarrage"""
    with app.app_context():
        DatabaseService.initialize_database()

if __name__ == "__main__":
    initialize_application()
    socketio.run(app, host=config.HOST, port=config.PORT, debug=app.config['DEBUG'])