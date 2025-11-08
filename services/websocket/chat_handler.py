from flask_socketio import join_room, emit
from services.notification_service import NotificationService

class ChatHandler:
    def __init__(self, socketio):
        self.socketio = socketio
    
    def register_handlers(self):
        """Enregistre les handlers de chat"""
        
        @self.socketio.on('join_chat')
        def handle_join_chat(data):
            self._handle_join_chat(data)
        
        @self.socketio.on('send_message')
        def handle_send_message(data):
            self._handle_send_message(data)
        
        @self.socketio.on('send_message_to_client')
        def handle_send_message_to_client(data):
            self._handle_send_message_to_client(data)
        
        @self.socketio.on('mark_message_read')
        def handle_mark_message_read(data):
            self._handle_mark_message_read(data)

    def _handle_join_chat(self, data):
        """Rejoint les rooms de chat"""
        session_id = data.get('session_id')
        role = data.get('role')
        user_id = data.get('user_id')
        
        join_room(f"chat_{session_id}")
        
        if role == 'livreur' or role == 'admin':
            join_room(f"chat_{session_id}_livreur")
        
        # Client rejoint sa room personnelle
        if role == 'client':
            join_room(f"chat_{session_id}_client_{user_id}")
        
        print(f'{role} {user_id} a rejoint le chat session {session_id}')

    def _handle_send_message(self, data):
        """Envoie un message à tous (comportement existant)"""
        session_id = data.get('session_id')
        expediteur_id = data.get('expediteur_id')
        role_expediteur = data.get('role_expediteur')
        contenu = data.get('contenu')
        
        message = NotificationService.envoyer_notification(
            session_id=session_id,
            utilisateur_id=expediteur_id,
            role_utilisateur=role_expediteur,
            type_notification='message',
            contenu=contenu
        )
        
        # Diffuser selon le rôle
        if role_expediteur == 'client':
            # Client → Livreur uniquement
            emit('new_chat_message', message, room=f"chat_{session_id}_livreur")
        else:
            # Livreur/Admin → Tous les participants
            emit('new_chat_message', message, room=f"chat_{session_id}")
        
        # Admin voit tous les messages
        emit('admin_new_message', message, room="notifications_admin")
        
        print(f' Message de {role_expediteur} {expediteur_id}: {contenu}')

    def _handle_send_message_to_client(self, data):
        """Envoie un message à un client spécifique (NOUVEAU)"""
        session_id = data.get('session_id')
        expediteur_id = data.get('expediteur_id')
        role_expediteur = data.get('role_expediteur')
        client_id = data.get('client_id')  # Client cible
        contenu = data.get('contenu')
        
        # Vérifier que l'expéditeur est livreur/admin
        if role_expediteur not in ['livreur', 'admin']:
            print(f' {role_expediteur} ne peut pas envoyer de message à un client spécifique')
            return
        
        # Vérifier que le client fait partie de la session
        if not self._client_in_session(session_id, client_id):
            print(f' Client {client_id} ne fait pas partie de la session {session_id}')
            return
        
        message = NotificationService.envoyer_notification(
            session_id=session_id,
            utilisateur_id=expediteur_id,
            role_utilisateur=role_expediteur,
            type_notification='message_privé',
            contenu=contenu
        )
        
        # Envoyer seulement au client cible
        emit('new_private_message', message, room=f"chat_{session_id}_client_{client_id}")
        
        # Livreur reçoit aussi une copie
        emit('new_private_message_sent', message, room=f"chat_{session_id}_livreur")
        
        # Admin voit tous les messages
        emit('admin_new_message', message, room="notifications_admin")
        
        print(f'Message privé de {role_expediteur} {expediteur_id} à client {client_id}: {contenu}')

    def _client_in_session(self, session_id, client_id):
        """Vérifie si un client fait partie d'une session"""
        from models.delivery import SessionLivraison
        session = SessionLivraison.query.get(session_id)
        if session and session.id_clients:
            return client_id in session.id_clients
        return False

    def _handle_mark_message_read(self, data):
        """Marque un message comme lu"""
        notification_id = data.get('notification_id')
        success = NotificationService.marquer_comme_lue(notification_id)
        
        if success:
            emit('message_marked_read', {
                'notification_id': notification_id,
                'utilisateur_id': data.get('utilisateur_id')
            })