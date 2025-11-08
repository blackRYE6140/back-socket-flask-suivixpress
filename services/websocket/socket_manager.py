from flask_socketio import SocketIO
from .position_handler import PositionHandler
from .notification_handler import NotificationHandler
from .chat_handler import ChatHandler

class SocketManager:
    def __init__(self, socketio: SocketIO):
        self.socketio = socketio
        self.position_handler = PositionHandler(socketio)
        self.notification_handler = NotificationHandler(socketio)
        self.chat_handler = ChatHandler(socketio)
    
    def initialize_handlers(self):
        """Initialise tous les handlers WebSocket"""
        
        @self.socketio.on('connect')
        def handle_connect():
            print('Client WebSocket connecté')
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            print('Client WebSocket déconnecté')
        
        # Délégation aux handlers spécialisés
        self.position_handler.register_handlers()
        self.notification_handler.register_handlers()
        self.chat_handler.register_handlers()