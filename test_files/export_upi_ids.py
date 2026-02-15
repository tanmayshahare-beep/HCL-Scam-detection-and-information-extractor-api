import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'api'))

# Get all UPI IDs from MongoDB
try:
    from utils.mongo_utils import get_mongo_manager
    
    # Connect to MongoDB
    mongo_mgr = get_mongo_manager()
    
    # Get the upi_ids collection
    collection = mongo_mgr.db['upi_ids']
    
    # Find all UPI IDs
    upi_documents = list(collection.find({}, {'value': 1, 'scammer_id': 1, 'session_id': 1, 'timestamp': 1}))
    
    # Write to a text file
    with open('all_upi_ids.txt', 'w') as f:
        f.write('All UPI IDs in the Database\n')
        f.write('=' * 50 + '\n\n')
        
        if upi_documents:
            for doc in upi_documents:
                f.write(f'UPI ID: {doc["value"]}\n')
                f.write(f'Scammer ID: {doc.get("scammer_id", "Unknown")}\n')
                f.write(f'Session ID: {doc.get("session_id", "Unknown")}\n')
                f.write(f'Timestamp: {doc.get("timestamp", "Unknown")}\n')
                f.write('-' * 30 + '\n')
        else:
            f.write('No UPI IDs found in the database.\n')
    
    print(f'Successfully exported {len(upi_documents)} UPI IDs to all_upi_ids.txt')
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()