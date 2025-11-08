from models.user import Admin, Livreur, Client
from models.delivery import SessionLivraison

class AuthService:
    @staticmethod
    def authenticate_user(email, password, role):
        """Authentifie un utilisateur et retourne ses infos + session"""
        if role == 'admin':
            user = Admin.query.filter_by(email=email, mot_de_passe=password).first()
        elif role == 'livreur':
            user = Livreur.query.filter_by(email=email, mot_de_passe=password).first()
        elif role == 'client':
            user = Client.query.filter_by(email=email, mot_de_passe=password).first()
        else:
            return None, "Rôle invalide"
        
        if not user:
            return None, "Email ou mot de passe incorrect"
        
        # Récupérer la session ACTIVE de l'utilisateur (statut = 'en cours')
        session_id = AuthService._get_user_active_session(user.id, role)
        
        return {
            'user': user.to_dict(),
            'role': role,
            'session_id': session_id
        }, None

    @staticmethod
    def _get_user_active_session(user_id, role):
        """Récupère l'id_session ACTIVE (en cours) depuis la BD"""
        if role == 'livreur':
            session = SessionLivraison.query.filter_by(
                id_livreur=user_id, 
                statut='en cours'  # Correction: cohérence avec la BD
            ).first()
            if session:
                return session.id_session
        
        elif role == 'client':
            sessions = SessionLivraison.query.filter_by(statut='en cours').all() 
            for session in sessions:
                if session.id_clients and user_id in session.id_clients:
                    return session.id_session
        
        # Si aucune session en cours, retourner null
        return None