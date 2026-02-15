from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB Configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("MONGO_DB_NAME", "honeypot_db")

class MongoManager:
    def __init__(self):
        self.client = None
        self.db = None
        self.connect()
    
    def connect(self):
        """Establish connection to MongoDB"""
        try:
            self.client = MongoClient(MONGO_URI)
            # Test the connection
            self.client.admin.command('ping')
            self.db = self.client[DB_NAME]
            print(f"[MONGO] Connected to MongoDB: {MONGO_URI}, Database: {DB_NAME}")
        except ConnectionFailure as e:
            print(f"[MONGO] Failed to connect to MongoDB: {e}")
            raise
    
    def get_collection(self, collection_name):
        """Get a specific collection from the database"""
        if self.db is None:
            self.connect()
        return self.db[collection_name]
    
    def close_connection(self):
        """Close the MongoDB connection"""
        if self.client:
            self.client.close()
            print("[MONGO] Connection closed")

# Global instance (lazy initialization)
mongo_manager = None

def get_mongo_manager():
    """Get the MongoDB manager instance, creating it if needed"""
    global mongo_manager
    if mongo_manager is None:
        mongo_manager = MongoManager()
    return mongo_manager

def get_mongo_client():
    """Get the global MongoDB client instance"""
    return get_mongo_manager()

def save_extracted_data_to_mongo(session_id: str, intelligence_data: dict, scammer_id: str = None):
    """
    Save extracted intelligence data to MongoDB
    """
    try:
        db = get_mongo_manager().db
        
        # Get the associated scammer ID
        if not scammer_id:
            from main import conversation_to_scammer_map
            scammer_id = conversation_to_scammer_map.get(session_id, "UNKNOWN")
        
        timestamp = datetime.now()
        
        # Prepare data for each collection
        collections_data = {
            'upi_ids': list(intelligence_data.get("upi_ids", set())),
            'urls': list(intelligence_data.get("urls", set())),
            'phones': list(intelligence_data.get("phones", set())),
            'bank_accounts': list(intelligence_data.get("bank_accounts", set())),
            'emails': list(intelligence_data.get("emails", set())),
            'pan_cards': list(intelligence_data.get("pan_cards", set())),
            'aadhaars': list(intelligence_data.get("aadhaars", set())),
            'keywords': list(intelligence_data.get("keywords", set()))
        }
        
        # Insert data into respective collections
        for collection_name, data_list in collections_data.items():
            if data_list:  # Only insert if there's data
                collection = db[collection_name]
                
                # Prepare documents to insert
                documents = []
                for item in data_list:
                    document = {
                        'session_id': session_id,
                        'scammer_id': scammer_id,
                        'value': item,
                        'timestamp': timestamp
                    }
                    
                    # Add URL-specific fields
                    if collection_name == 'urls' and intelligence_data.get("url_checks"):
                        url_check = intelligence_data["url_checks"].get(item, {})
                        document.update({
                            'is_malicious': url_check.get('is_malicious'),
                            'risk_level': url_check.get('risk_level'),
                            'url_details': url_check.get('details', {}),
                            'status': url_check.get('status')
                        })
                    
                    documents.append(document)
                
                # Insert documents
                collection.insert_many(documents)
        
        print(f"[MONGO] Extracted data saved for session {session_id} (Scammer: {scammer_id})")
        return True
        
    except Exception as e:
        print(f"[MONGO] Error saving data for session {session_id}: {e}")
        return False

def save_scammer_data_to_mongo(scammer_data: dict):
    """
    Save scammer data to MongoDB
    """
    try:
        db = get_mongo_manager().db
        collection = db['scammers']
        
        # Prepare the scammer document
        scammer_doc = {
            'scammer_id': scammer_data['scammer_id'],
            'created_at': scammer_data.get('created_at', datetime.now().isoformat()),
            'upi_ids': list(scammer_data.get('upi_ids', set())),
            'phones': list(scammer_data.get('phones', set())),
            'urls': list(scammer_data.get('urls', set())),
            'bank_accounts': list(scammer_data.get('bank_accounts', set())),
            'emails': list(scammer_data.get('emails', set())),
            'pan_cards': list(scammer_data.get('pan_cards', set())),
            'aadhaars': list(scammer_data.get('aadhaars', set())),
            'keywords': list(scammer_data.get('keywords', set())),
            'conversations': list(scammer_data.get('conversations', set())),
            'total_conversations': scammer_data.get('total_conversations', 1),
            'updated_at': datetime.now()
        }
        
        # Upsert the scammer document (insert if doesn't exist, update if exists)
        collection.update_one(
            {'scammer_id': scammer_data['scammer_id']},
            {'$set': scammer_doc},
            upsert=True
        )
        
        print(f"[MONGO] Scammer data saved for {scammer_data['scammer_id']}")
        return True
        
    except Exception as e:
        print(f"[MONGO] Error saving scammer data: {e}")
        return False

def find_existing_scammer_in_db(session_data: dict):
    """
    Find if this session belongs to an existing scammer based on shared data in MongoDB
    """
    try:
        db = get_mongo_manager().db
        collection = db['scammers']
        
        # Convert session data to comparable format
        session_upis = set(session_data.get("upi_ids", []))
        session_phones = set(session_data.get("phones", []))
        session_urls = set(session_data.get("urls", []))
        session_banks = set(session_data.get("bank_accounts", []))
        session_pans = set(session_data.get("pan_cards", []))
        session_aadhaars = set(session_data.get("aadhaars", []))
        
        # Query for any scammer with matching data
        query = {
            '$or': []
        }
        
        if session_upis:
            query['$or'].append({'upi_ids': {'$in': list(session_upis)}})
        if session_phones:
            query['$or'].append({'phones': {'$in': list(session_phones)}})
        if session_urls:
            query['$or'].append({'urls': {'$in': list(session_urls)}})
        if session_banks:
            query['$or'].append({'bank_accounts': {'$in': list(session_banks)}})
        if session_pans:
            query['$or'].append({'pan_cards': {'$in': list(session_pans)}})
        if session_aadhaars:
            query['$or'].append({'aadhaars': {'$in': list(session_aadhaars)}})
        
        if not query['$or']:  # If no criteria to search
            return None
            
        # Find matching scammer
        result = collection.find_one(query, {'scammer_id': 1})
        
        if result:
            return result['scammer_id']
        else:
            return None
            
    except Exception as e:
        print(f"[MONGO] Error finding existing scammer: {e}")
        return None

def get_conversation_to_scammer_mapping():
    """
    Retrieve the conversation to scammer mapping from MongoDB
    """
    try:
        db = get_mongo_manager().db
        collection = db['conversation_mappings']
        
        mapping = {}
        for doc in collection.find({}, {'session_id': 1, 'scammer_id': 1}):
            mapping[doc['session_id']] = doc['scammer_id']
        
        return mapping
    except Exception as e:
        print(f"[MONGO] Error retrieving conversation to scammer mapping: {e}")
        return {}

def save_conversation_scammer_mapping(session_id: str, scammer_id: str):
    """
    Save the conversation to scammer mapping in MongoDB
    """
    try:
        db = get_mongo_manager().db
        collection = db['conversation_mappings']
        
        mapping_doc = {
            'session_id': session_id,
            'scammer_id': scammer_id,
            'timestamp': datetime.now()
        }
        
        # Upsert the mapping
        collection.update_one(
            {'session_id': session_id},
            {'$set': mapping_doc},
            upsert=True
        )
        
        return True
    except Exception as e:
        print(f"[MONGO] Error saving conversation to scammer mapping: {e}")
        return False