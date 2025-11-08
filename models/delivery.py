from .user import db
from datetime import datetime

class SessionLivraison(db.Model):
    __tablename__ = 'session_livraison'
    id_session = db.Column(db.String(6), primary_key=True)
    id_admin = db.Column(db.Integer, db.ForeignKey('admin.id'), nullable=False)
    id_livreur = db.Column(db.Integer, db.ForeignKey('livreur.id'), nullable=False)
    id_clients = db.Column(db.JSON)  # [1, 2, 3] comme dans votre BD
    statut = db.Column(db.String(20), default='en attente')  # Correction: 'en cours' au lieu de 'active'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    termine_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id_session': self.id_session,
            'id_admin': self.id_admin,
            'id_livreur': self.id_livreur,
            'id_clients': self.id_clients,
            'statut': self.statut,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'termine_at': self.termine_at.isoformat() if self.termine_at else None
        }