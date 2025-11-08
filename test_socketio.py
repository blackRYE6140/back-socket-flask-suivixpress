import socketio
import time

# Client Socket.IO
sio = socketio.Client()

@sio.event
def connect():
    print('✅ Connecté au serveur WebSocket')

@sio.event
def disconnect():
    print('❌ Déconnecté du serveur')

@sio.event
def livreur_position(data):
    print(f'📍 Position livreur reçue: {data}')

@sio.event
def new_chat_message(data):
    print(f'💬 Message reçu: {data}')

@sio.event
def nouvelle_livraison(data):
    print(f'🔔 Notification: {data}')

def test_positions():
    """Test des positions"""
    print("\n🚀 Test des positions...")
    
    # Livreur rejoint
    sio.emit('join_session_position', {
        'session_id': 'MADA01',
        'role': 'livreur',
        'user_id': 1
    })
    
    # Livreur envoie position
    sio.emit('position_update', {
        'session_id': 'MADA01',
        'role': 'livreur',
        'user_id': 1,
        'position': {'lat': -18.8792, 'lng': 47.5079, 'address': 'Analakely'}
    })
    
    time.sleep(1)
    
    # Client rejoint
    sio.emit('join_session_position', {
        'session_id': 'MADA01', 
        'role': 'client',
        'user_id': 1
    })

def test_chat():
    """Test du chatbot"""
    print("\n💬 Test du chat...")
    
    # Rejoindre le chat
    sio.emit('join_chat', {
        'session_id': 'MADA01',
        'role': 'client', 
        'user_id': 1
    })
    
    # Envoyer message
    sio.emit('send_message', {
        'session_id': 'MADA01',
        'expediteur_id': 1,
        'role_expediteur': 'client',
        'contenu': 'Bonjour, je suis prêt pour la livraison !'
    })
    
    time.sleep(1)
    
    # Livreur répond
    sio.emit('send_message', {
        'session_id': 'MADA01',
        'expediteur_id': 1, 
        'role_expediteur': 'livreur',
        'contenu': 'J\'arrive dans 10 minutes !'
    })

def test_admin():
    """Test admin"""
    print("\n👑 Test admin...")
    
    sio.emit('admin_join_all_positions', {
        'admin_id': 1
    })
    
    sio.emit('join_notifications', {
        'user_id': 1,
        'role': 'admin'
    })

def test_message_prive():
    """Test envoi message à client spécifique"""
    print("\n🔒 Test message privé...")
    
    # Livreur envoie message au client 1 seulement
    sio.emit('send_message_to_client', {
        'session_id': 'MADA01',
        'expediteur_id': 1,
        'role_expediteur': 'livreur',
        'client_id': 1,  # Client spécifique
        'contenu': 'Message privé: Votre colis est spécial, soyez prêt!'
    })
    
    time.sleep(1)
    
    # Admin envoie message au client 2
    sio.emit('send_message_to_client', {
        'session_id': 'MADA01', 
        'expediteur_id': 1,
        'role_expediteur': 'admin',
        'client_id': 2,
        'contenu': 'Message admin: Livraison prioritaire!'
    })
    
if __name__ == "__main__":
    try:
        # Se connecter
        sio.connect('http://localhost:5000')
        print("🔗 Connexion établie")
        
        # Lancer les tests
        test_positions()
        time.sleep(2)
        
        test_chat() 
        time.sleep(2)
        
        test_admin()
        time.sleep(2)
        
        # Garder la connexion
        print("\n⏳ Tests terminés, maintien de la connexion...")
        time.sleep(10)
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
    finally:
        sio.disconnect()
