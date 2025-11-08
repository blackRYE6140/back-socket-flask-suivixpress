from flask_socketio import join_room, emit

class PositionHandler:
    def __init__(self, socketio):
        self.socketio = socketio
    
    def register_handlers(self):
        """Enregistre les handlers de position"""
        
        @self.socketio.on('join_session_position')
        def handle_join_position(data):
            self._handle_join_position(data)
        
        @self.socketio.on('position_update')
        def handle_position_update(data):
            self._handle_position_update(data)
        
        @self.socketio.on('admin_join_all_positions')
        def handle_admin_join_all(data):
            self._handle_admin_join_all(data)

    def _handle_join_position(self, data):
        """Gère la connexion aux rooms de position"""
        session_id = data.get('session_id')
        role = data.get('role')
        user_id = data.get('user_id')
        
        join_room(session_id)
        
        if role == 'livreur':
            livreur_room = f"{session_id}_livreur"
            join_room(livreur_room)
            print(f'🚚 Livreur {user_id} a rejoint la room position: {livreur_room}')
        elif role == 'admin':
            join_room("admin_global")
            print(f'👑 Admin {user_id} a rejoint la room globale admin')
        
        print(f'📍 {role} {user_id} rejoint positions session {session_id}')

    def _handle_position_update(self, data):
        """Gère les mises à jour de position"""
        session_id = data.get('session_id')
        role = data.get('role')
        position = data.get('position')
        user_id = data.get('user_id')
        
        print(f'📍 Position reçue - Session: {session_id}, Rôle: {role}, User: {user_id}')
        
        if role == 'livreur':
            self._diffuser_position_livreur(session_id, user_id, position)
        elif role == 'client':
            self._diffuser_position_client(session_id, user_id, position)

    def _diffuser_position_livreur(self, session_id, user_id, position):
        """Diffuse la position d'un livreur"""
        emit('livreur_position', {
            'position': position,
            'user_id': user_id,
            'session_id': session_id,
            'timestamp': self._get_timestamp()
        }, room=session_id)
        
        emit('admin_livreur_position', {
            'position': position,
            'user_id': user_id,
            'session_id': session_id,
            'livreur_nom': self._get_livreur_name(user_id),
            'timestamp': self._get_timestamp()
        }, room="admin_global")

    def _diffuser_position_client(self, session_id, user_id, position):
        """Diffuse la position d'un client"""
        livreur_room = f"{session_id}_livreur"
        emit('client_position', {
            'position': position,
            'user_id': user_id,
            'session_id': session_id,
            'timestamp': self._get_timestamp()
        }, room=livreur_room)
        
        emit('admin_client_position', {
            'position': position,
            'user_id': user_id,
            'session_id': session_id,
            'client_nom': self._get_client_name(user_id),
            'livreur_id': self._get_livreur_id_from_session(session_id),
            'timestamp': self._get_timestamp()
        }, room="admin_global")

    def _handle_admin_join_all(self, data):
        """Admin rejoint toutes les sessions"""
        from models.delivery import SessionLivraison
        
        admin_id = data.get('admin_id')
        join_room("admin_global")
        
        sessions_actives = SessionLivraison.query.filter_by(statut='en cours').all()
        for session in sessions_actives:
            join_room(session.id_session)
        
        sessions_data = []
        for session in sessions_actives:
            sessions_data.append({
                'session_id': session.id_session,
                'livreur_id': session.id_livreur,
                'livreur_nom': self._get_livreur_name(session.id_livreur),
                'clients_count': len(session.id_clients) if session.id_clients else 0,
                'clients': self._get_clients_info(session.id_clients)
            })
        
        emit('admin_sessions_list', {
            'sessions': sessions_data,
            'total_sessions': len(sessions_actives),
            'message': 'Admin connecté à toutes les sessions'
        }, room="admin_global")
        
        print(f'Admin {admin_id} connecté à {len(sessions_actives)} sessions actives')

    def _get_timestamp(self):
        from datetime import datetime
        return datetime.utcnow().isoformat()

    def _get_livreur_name(self, livreur_id):
        from models.user import Livreur
        livreur = Livreur.query.get(livreur_id)
        return livreur.nom if livreur else f"Livreur_{livreur_id}"

    def _get_client_name(self, client_id):
        from models.user import Client
        client = Client.query.get(client_id)
        return client.nom if client else f"Client_{client_id}"

    def _get_livreur_id_from_session(self, session_id):
        from models.delivery import SessionLivraison
        session = SessionLivraison.query.get(session_id)
        return session.id_livreur if session else None

    def _get_clients_info(self, clients_ids):
        from models.user import Client
        if not clients_ids:
            return []
        clients = Client.query.filter(Client.id.in_(clients_ids)).all()
        return [{'id': client.id, 'nom': client.nom, 'email': client.email} for client in clients]