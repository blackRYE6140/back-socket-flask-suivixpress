from flask import Blueprint, request, jsonify
from services.delivery_service import DeliveryService

deliveries_bp = Blueprint('deliveries', __name__)

@deliveries_bp.route('/sessions', methods=['GET'])
def get_sessions():
    sessions = DeliveryService.get_all_sessions()
    return jsonify({'sessions': sessions})

@deliveries_bp.route('/sessions/<session_id>', methods=['GET'])
def get_session(session_id):
    session = DeliveryService.get_session_by_id(session_id)
    if session:
        return jsonify({'session': session})
    else:
        return jsonify({'error': 'Session non trouvée'}), 404

@deliveries_bp.route('/user/<int:user_id>/sessions', methods=['GET'])
def get_user_sessions(user_id):
    role = request.args.get('role')
    
    if not role:
        return jsonify({'error': 'Paramètre role requis'}), 400
    
    sessions = DeliveryService.get_user_sessions(user_id, role)
    
    if sessions:
        return jsonify({'sessions': sessions})
    else:
        return jsonify({'error': 'Aucune session active trouvée'}), 404

@deliveries_bp.route('/user/<int:user_id>/primary_session', methods=['GET'])
def get_primary_session(user_id):
    role = request.args.get('role')
    
    if not role:
        return jsonify({'error': 'Paramètre role requis'}), 400
    
    session = DeliveryService.get_primary_session(user_id, role)
    
    if session:
        return jsonify({'session': session})
    else:
        return jsonify({'error': 'Aucune session active trouvée'}), 404

@deliveries_bp.route('/test', methods=['GET'])
def test():
    return jsonify({'message': 'Deliveries routes working!'})



@deliveries_bp.route('/admin/active-deliveries', methods=['GET'])
def get_admin_active_deliveries():
    """Route pour l'admin - toutes les livraisons actives avec détails"""
    deliveries = DeliveryService.get_all_active_deliveries_for_admin()
    return jsonify({
        'total_active': len(deliveries),
        'deliveries': deliveries
    })

@deliveries_bp.route('/admin/livreur/<int:livreur_id>/delivery', methods=['GET'])
def get_delivery_by_livreur(livreur_id):
    """Route pour l'admin - détails d'une livraison par livreur"""
    delivery = DeliveryService.get_delivery_details_by_livreur(livreur_id)
    
    if delivery:
        return jsonify({'delivery': delivery})
    else:
        return jsonify({'error': 'Aucune livraison active pour ce livreur'}), 404

@deliveries_bp.route('/admin/livreurs/actifs', methods=['GET'])
def get_active_livreurs():
    """Route pour l'admin - tous les livreurs actifs avec leurs sessions"""
    from models.user import Livreur
    from models.delivery import SessionLivraison
    
    livreurs_actifs = Livreur.query.filter_by(statut='actif').all()
    
    result = []
    for livreur in livreurs_actifs:
        session = SessionLivraison.query.filter_by(
            id_livreur=livreur.id, 
            statut='en cours'
        ).first()
        
        livreur_data = livreur.to_dict()
        livreur_data['has_active_delivery'] = session is not None
        livreur_data['active_session'] = session.to_dict() if session else None
        
        result.append(livreur_data)
    
    return jsonify({
        'total_livreurs_actifs': len(livreurs_actifs),
        'livreurs': result
    })