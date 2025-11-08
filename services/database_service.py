import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from config import config
from models.user import db
import logging

logger = logging.getLogger(__name__)

class DatabaseService:
    @staticmethod
    def create_database_if_not_exists():
        """Crée la base de données si elle n'existe pas"""
        try:
            # Se connecter à la base de données postgres par défaut
            conn = psycopg2.connect(
                dbname= config.DB_NAME,
                user=config.DB_USER,
                password=config.DB_PASS,
                host=config.DB_HOST
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            # Vérifier si la base de données existe
            cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = %s", (config.DB_NAME,))
            exists = cursor.fetchone()
            
            if not exists:
                logger.info(f"Création de la base de données: {config.DB_NAME}")
                cursor.execute(f'CREATE DATABASE {config.DB_NAME}')
                logger.info("Base de données créée avec succès")
            else:
                logger.info("Base de données existe déjà")
            
            cursor.close()
            conn.close()
            
        except Exception as e:
            logger.error(f"Erreur lors de la création de la base de données: {e}")
            raise

    @staticmethod
    def initialize_sample_data():
        """Insère les données d'exemple si elles n'existent pas"""
        from models.user import Admin, Livreur, Client
        from models.delivery import SessionLivraison
        from datetime import datetime
        
        try:
            # Vérifier et créer les administrateurs
            if Admin.query.count() == 0:
                admins = [
                    Admin(email='admin@gmail.com', mot_de_passe='admin', nom='Rakoto Andriamalala'),
                    Admin(email='superadmin@gmail.com', mot_de_passe='superadmin', nom='Nirina Rasoanaivo')
                ]
                db.session.bulk_save_objects(admins)
                logger.info("Administrateurs créés")

            # Vérifier et créer les livreurs
            if Livreur.query.count() == 0:
                livreurs = [
                    Livreur(email='livreur1@gmail.com', mot_de_passe='livreur1', nom='Jean Randria', telephone='+261341234567', statut='actif'),
                    Livreur(email='livreur2@gmail.com', mot_de_passe='livreur2', nom='Marie Razafy', telephone='+261331234568', statut='actif'),
                    Livreur(email='livreur3@gmail.com', mot_de_passe='livreur3', nom='Pierrot Rakotobe', telephone='+261321234569', statut='actif')
                ]
                db.session.bulk_save_objects(livreurs)
                logger.info("Livreurs créés")

            # Vérifier et créer les clients
            if Client.query.count() == 0:
                clients = [
                    Client(email='client1@gmail.com', mot_de_passe='client1', nom='Miary Andriamanjato', telephone='+261331112233'),
                    Client(email='client2@gmail.com', mot_de_passe='client2', nom='Tahina Razafindraleva', telephone='+261341122334'),
                    Client(email='client3@gmail.com', mot_de_passe='client3', nom='Sarobidy Rakotondrabe', telephone='+261321132435')
                ]
                db.session.bulk_save_objects(clients)
                logger.info("Clients créés")

            # Vérifier et créer les sessions de livraison
            if SessionLivraison.query.count() == 0:
                sessions = [
                    SessionLivraison(id_session='MADA01', id_admin=1, id_livreur=1, id_clients=[1, 2], statut='en cours'),
                    SessionLivraison(id_session='MADA02', id_admin=1, id_livreur=2, id_clients=[3], statut='en cours'),
                    SessionLivraison(id_session='MADA03', id_admin=2, id_livreur=3, id_clients=[1, 3], statut='en attente')
                ]
                db.session.bulk_save_objects(sessions)
                logger.info("Sessions de livraison créées")

            db.session.commit()
            logger.info("Données d'exemple initialisées avec succès")

        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de l'initialisation des données: {e}")
            raise

    @staticmethod
    def initialize_database():
        """Initialise complètement la base de données"""
        try:
            # Créer la base de données si elle n'existe pas
            DatabaseService.create_database_if_not_exists()
            
            # Créer toutes les tables
            db.create_all()
            logger.info("Tables créées avec succès")
            
            # Insérer les données d'exemple
            DatabaseService.initialize_sample_data()
            
            return True
            
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de la base de données: {e}")
            return False