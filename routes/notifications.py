from flask import Blueprint, request, jsonify
from services.notification_service import NotificationService

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('/utilisateur/<int:utilisateur_id>', methods=['GET'])
def obtenir_notifications_utilisateur(utilisateur_id):
    role = request.args.get('role')
    
    if not role:
        return jsonify({'error': 'Paramètre role requis'}), 400
    
    notifications = NotificationService.obtenir_notifications_utilisateur(utilisateur_id, role)
    return jsonify({'notifications': notifications})

@notifications_bp.route('/session/<session_id>', methods=['GET'])
def obtenir_notifications_session(session_id):
    notifications = NotificationService.obtenir_notifications_session(session_id)
    return jsonify({'notifications': notifications})

@notifications_bp.route('/<int:notification_id>/marquer-lue', methods=['PUT'])
def marquer_notification_lue(notification_id):
    success = NotificationService.marquer_comme_lue(notification_id)
    
    if success:
        return jsonify({'message': 'Notification marquée comme lue'})
    else:
        return jsonify({'error': 'Notification non trouvée'}), 404

# AJOUTER cette route manquante
@notifications_bp.route('/admin/nouvelles-livraisons', methods=['GET'])
def obtenir_nouvelles_livraisons_admin():
    """Notifications de nouvelles livraisons pour admin"""
    notifications = NotificationService.obtenir_nouvelle_livraison_admin()
    return jsonify({'notifications': notifications})