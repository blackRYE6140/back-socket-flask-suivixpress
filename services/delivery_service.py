from models.delivery import SessionLivraison
from models.user import Livreur, Client

class DeliveryService:
    @staticmethod
    def get_all_sessions():  # RENOMMER get_active_sessions → get_all_sessions
        """Récupère toutes les sessions"""
        sessions = SessionLivraison.query.all()  # CHANGEMENT: .all() au lieu de filter
        return [session.to_dict() for session in sessions]

    @staticmethod
    def get_active_sessions():  # GARDER pour sessions actives
        """Récupère seulement les sessions actives (en cours)"""
        sessions = SessionLivraison.query.filter_by(statut='en cours').all()
        return [session.to_dict() for session in sessions]

    @staticmethod
    def get_session_by_id(session_id):
        """Récupère une session par son ID"""
        session = SessionLivraison.query.get(session_id)
        return session.to_dict() if session else None

    @staticmethod
    def get_user_sessions(user_id, role):  # AJOUTER cette méthode manquante
        """Récupère les sessions d'un utilisateur"""
        if role == 'livreur':
            sessions = SessionLivraison.query.filter_by(id_livreur=user_id).all()
        elif role == 'client':
            sessions = SessionLivraison.query.filter(
                SessionLivraison.id_clients.contains([user_id])
            ).all()
        else:
            sessions = []
        
        return [session.to_dict() for session in sessions]

    @staticmethod
    def get_primary_session(user_id, role):  # AJOUTER cette méthode manquante
        """Récupère la session principale d'un utilisateur"""
        if role == 'livreur':
            session = SessionLivraison.query.filter_by(
                id_livreur=user_id, 
                statut='en cours'
            ).first()
        elif role == 'client':
            session = SessionLivraison.query.filter(
                SessionLivraison.id_clients.contains([user_id]),
                SessionLivraison.statut == 'en cours'
            ).first()
        else:
            session = None
        
        return session.to_dict() if session else None

    @staticmethod
    def get_all_active_deliveries_for_admin():
        """Récupère toutes les livraisons actives pour l'admin avec détails"""
        sessions = SessionLivraison.query.filter_by(statut='en cours').all()
        
        result = []
        for session in sessions:
            # Récupérer les infos du livreur
            livreur = Livreur.query.get(session.id_livreur)
            
            # Récupérer les infos des clients
            clients_info = []
            if session.id_clients:
                clients = Client.query.filter(Client.id.in_(session.id_clients)).all()
                clients_info = [client.to_dict() for client in clients]
            
            session_data = session.to_dict()
            session_data['livreur_details'] = livreur.to_dict() if livreur else None
            session_data['clients_details'] = clients_info
            
            result.append(session_data)
        
        return result

    @staticmethod
    def get_delivery_details_by_livreur(livreur_id):
        """Récupère les détails d'une livraison par livreur"""
        session = SessionLivraison.query.filter_by(
            id_livreur=livreur_id, 
            statut='en cours'
        ).first()
        
        if not session:
            return None
        
        # Récupérer les infos du livreur
        livreur = Livreur.query.get(session.id_livreur)
        
        # Récupérer les infos des clients
        clients_info = []
        if session.id_clients:
            clients = Client.query.filter(Client.id.in_(session.id_clients)).all()
            clients_info = [client.to_dict() for client in clients]
        
        session_data = session.to_dict()
        session_data['livreur_details'] = livreur.to_dict() if livreur else None
        session_data['clients_details'] = clients_info
        
        return session_data