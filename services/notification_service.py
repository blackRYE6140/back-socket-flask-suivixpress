from models.notification import Notification
from models.user import db

class NotificationService:
    @staticmethod
    def envoyer_notification(session_id, utilisateur_id, role_utilisateur, type_notification, contenu):
        """Envoie une notification et la diffuse via WebSocket"""
        notification = Notification(
            session_id=session_id,
            utilisateur_id=utilisateur_id,
            role_utilisateur=role_utilisateur,
            type_notification=type_notification,
            contenu=contenu
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return notification.to_dict()

    @staticmethod
    def obtenir_notifications_utilisateur(utilisateur_id, role_utilisateur, limite=50):
        """Récupère les notifications d'un utilisateur"""
        notifications = Notification.query.filter_by(
            utilisateur_id=utilisateur_id,
            role_utilisateur=role_utilisateur
        ).order_by(Notification.date_creation.desc()).limit(limite).all()
        
        return [notif.to_dict() for notif in notifications]

    @staticmethod
    def obtenir_notifications_session(session_id):
        """Récupère toutes les notifications d'une session"""
        notifications = Notification.query.filter_by(
            session_id=session_id
        ).order_by(Notification.date_creation.asc()).all()
        
        return [notif.to_dict() for notif in notifications]

    @staticmethod
    def marquer_comme_lue(notification_id):
        """Marque une notification comme lue"""
        notification = Notification.query.get(notification_id)
        if notification:
            notification.est_lue = True
            db.session.commit()
            return True
        return False

    @staticmethod
    def obtenir_nouvelle_livraison_admin():  # AJOUTER cette méthode
        """Récupère les notifications de nouvelles livraisons pour admin"""
        notifications = Notification.query.filter_by(
            type_notification='nouvelle_livraison'
        ).order_by(Notification.date_creation.desc()).all()
        
        return [notif.to_dict() for notif in notifications]
    
    @staticmethod
    def envoyer_notification_privee(session_id, expediteur_id, role_expediteur, client_id, contenu):
        """Envoie une notification privée à un client spécifique"""
        notification = Notification(
            session_id=session_id,
            utilisateur_id=expediteur_id,
            role_utilisateur=role_expediteur,
            type_notification='message_privé',
            contenu=f"À client_{client_id}: {contenu}"
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return notification.to_dict()