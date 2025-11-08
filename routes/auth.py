from flask import Blueprint, request, jsonify
from services.auth_service import AuthService

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    role = data.get('role')
    
    result, error = AuthService.authenticate_user(email, password, role)
    
    if error:
        return jsonify({'error': error}), 401
    
    # Si aucune session active, informer l'utilisateur
    if result['session_id'] is None:
        return jsonify({
            'message': 'Connexion réussie mais aucune livraison en cours',
            'user': result['user'],
            'role': result['role'],
            'session_id': None,
            'has_active_delivery': False
        }), 200
    
    return jsonify({
        'message': 'Connexion réussie',
        'user': result['user'],
        'role': result['role'],
        'session_id': result['session_id'],
        'has_active_delivery': True
    }), 200