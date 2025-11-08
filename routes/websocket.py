from services.websocket.socket_manager import SocketManager 

def init_socketio(socketio):
    """Initialise le service WebSocket"""
    socket_manager = SocketManager(socketio)  
    socket_manager.initialize_handlers()