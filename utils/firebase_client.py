"""
Firebase client for E-Voting System
"""
import firebase_admin
from firebase_admin import credentials, firestore, auth
from config import Config
import json

class FirebaseClient:
    """Firebase client for database operations"""
    
    def __init__(self):
        self.db = None
        self._initialize_firebase()
    
    def _initialize_firebase(self):
        """Initialize Firebase Admin SDK"""
        try:
            # Check if Firebase is already initialized
            if not firebase_admin._apps:
                # Create credentials from environment variables
                cred_dict = {
                    "type": "service_account",
                    "project_id": Config.FIREBASE_PROJECT_ID,
                    "private_key_id": Config.FIREBASE_PRIVATE_KEY_ID,
                    "private_key": Config.FIREBASE_PRIVATE_KEY,
                    "client_email": Config.FIREBASE_CLIENT_EMAIL,
                    "client_id": Config.FIREBASE_CLIENT_ID,
                    "auth_uri": Config.FIREBASE_AUTH_URI,
                    "token_uri": Config.FIREBASE_TOKEN_URI
                }
                
                cred = credentials.Certificate(cred_dict)
                firebase_admin.initialize_app(cred)
            
            self.db = firestore.client()
            print("Firebase initialized successfully")
            
        except Exception as e:
            print(f"Error initializing Firebase: {e}")
            raise
    
    def get_collection(self, collection_name):
        """Get a Firestore collection reference"""
        return self.db.collection(collection_name)
    
    def add_document(self, collection_name, document_data, document_id=None):
        """Add a document to a collection"""
        try:
            collection_ref = self.get_collection(collection_name)
            if document_id:
                doc_ref = collection_ref.document(document_id)
                doc_ref.set(document_data)
                return document_id
            else:
                doc_ref = collection_ref.add(document_data)
                # Store the document ID in the document data for future reference
                doc_id = doc_ref[1].id
                doc_ref[1].update({'id': doc_id})
                return doc_id
        except Exception as e:
            print(f"Error adding document to {collection_name}: {e}")
            raise
    
    def get_document(self, collection_name, document_id):
        """Get a document from a collection"""
        try:
            doc_ref = self.get_collection(collection_name).document(document_id)
            doc = doc_ref.get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            print(f"Error getting document from {collection_name}: {e}")
            raise
    
    def update_document(self, collection_name, document_id, update_data):
        """Update a document in a collection"""
        try:
            doc_ref = self.get_collection(collection_name).document(document_id)
            doc_ref.update(update_data)
            return True
        except Exception as e:
            print(f"Error updating document in {collection_name}: {e}")
            raise
    
    def delete_document(self, collection_name, document_id):
        """Delete a document from a collection"""
        try:
            doc_ref = self.get_collection(collection_name).document(document_id)
            doc_ref.delete()
            return True
        except Exception as e:
            print(f"Error deleting document from {collection_name}: {e}")
            raise
    
    def query_collection(self, collection_name, field, operator, value):
        """Query a collection with a filter"""
        try:
            collection_ref = self.get_collection(collection_name)
            query = collection_ref.where(field, operator, value)
            docs = query.stream()
            result = []
            for doc in docs:
                doc_data = doc.to_dict()
                doc_data['firestore_id'] = doc.id  # Store the actual Firestore document ID
                result.append(doc_data)
            return result
        except Exception as e:
            print(f"Error querying collection {collection_name}: {e}")
            raise
    
    def get_all_documents(self, collection_name):
        """Get all documents from a collection"""
        try:
            collection_ref = self.get_collection(collection_name)
            docs = collection_ref.stream()
            result = []
            for doc in docs:
                doc_data = doc.to_dict()
                doc_data['firestore_id'] = doc.id  # Store the actual Firestore document ID
                result.append(doc_data)
            return result
        except Exception as e:
            print(f"Error getting all documents from {collection_name}: {e}")
            raise
