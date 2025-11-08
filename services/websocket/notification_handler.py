from flask_socketio import join_room, emit
from services.notification_service import NotificationService

class NotificationHandler:
    def __init__(self, socketio):
        self.socketio = socketio
    
    def register_handlers(self):
        """Enregistre les handlers de notification"""
        
        @self.socketio.on('join_notifications')
        def handle_join_notifications(data):
            self._handle_join_notifications(data)
        
        @self.socketio.on('send_notification')
        def handle_send_notification(data):
            self._handle_send_notification(data)
        
        @self.socketio.on('mark_notification_read')
        def handle_mark_notification_read(data):
            self._handle_mark_notification_read(data)

    def _handle_join_notifications(self, data):
        """Rejoint les rooms de notification"""
        user_id = data.get('user_id')
        role = data.get('role')
        
        join_room(f"notifications_{user_id}")
        
        if role == 'admin':
            join_room("notifications_admin")
            print(f'Admin {user_id} a rejoint les notifications admin')

    def _handle_send_notification(self, data):
        """Envoie une notification"""
        session_id = data.get('session_id')
        utilisateur_id = data.get('utilisateur_id')
        role_utilisateur = data.get('role_utilisateur')
        type_notification = data.get('type_notification')
        contenu = data.get('contenu')
        
        notification = NotificationService.envoyer_notification(
            session_id, utilisateur_id, role_utilisateur, type_notification, contenu
        )
        
        # Diffuser selon le type
        if type_notification == 'nouvelle_livraison':
            self._diffuser_nouvelle_livraison(notification)
        elif type_notification == 'statut_livraison':
            self._diffuser_statut_livraison(notification)
        elif type_notification == 'message':
            self._diffuser_message_notification(notification)

    def _diffuser_nouvelle_livraison(self, notification):
        """Diffuse une nouvelle livraison"""
        emit('nouvelle_livraison', notification, 
             room=f"notifications_{notification['utilisateur_id']}")
        emit('admin_nouvelle_livraison', notification, 
             room="notifications_admin")

    def _diffuser_statut_livraison(self, notification):
        """Diffuse un changement de statut"""
        emit('statut_livraison', notification, 
             room=notification['session_id'])

    def _diffuser_message_notification(self, notification):
        """Diffuse une notification de message"""
        emit('notification_message', notification, 
             room=f"notifications_{notification['utilisateur_id']}")

    def _handle_mark_notification_read(self, data):
        """Marque une notification comme lue"""
        notification_id = data.get('notification_id')
        success = NotificationService.marquer_comme_lue(notification_id)
        
        if success:
            emit('notification_marked_read', {'notification_id': notification_id})