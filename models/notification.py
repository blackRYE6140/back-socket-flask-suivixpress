from .user import db
from datetime import datetime

class Notification(db.Model):
    __tablename__ = 'notification'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(6), db.ForeignKey('session_livraison.id_session'))
    utilisateur_id = db.Column(db.Integer, nullable=False)
    role_utilisateur = db.Column(db.String(20), nullable=False)  # admin, livreur, client
    type_notification = db.Column(db.String(30), nullable=False)  # nouvelle_livraison, message, statut
    contenu = db.Column(db.Text, nullable=False)
    est_lue = db.Column(db.Boolean, default=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'session_id': self.session_id,
            'utilisateur_id': self.utilisateur_id,
            'role_utilisateur': self.role_utilisateur,
            'type_notification': self.type_notification,
            'contenu': self.contenu,
            'est_lue': self.est_lue,
            'date_creation': self.date_creation.isoformat()
        }