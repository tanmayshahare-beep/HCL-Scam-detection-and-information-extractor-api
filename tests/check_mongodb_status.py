#!/usr/bin/env python3
"""
Quick test to verify the scammer tracking system is working by checking the MongoDB database
"""

import os
import sys

# Add the api directory to the path to import the functions
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

def check_mongodb_status():
    """Check the MongoDB scammer tracking system status"""
    try:
        from utils.mongo_utils import get_mongo_manager
        
        # Connect to MongoDB
        mongo_mgr = get_mongo_manager()
        
        # Get the scammers collection
        scammers_collection = mongo_mgr.db['scammers']
        upi_ids_collection = mongo_mgr.db['upi_ids']
        phones_collection = mongo_mgr.db['phones']
        urls_collection = mongo_mgr.db['urls']
        bank_accounts_collection = mongo_mgr.db['bank_accounts']
        emails_collection = mongo_mgr.db['emails']
        pan_cards_collection = mongo_mgr.db['pan_cards']
        aadhaars_collection = mongo_mgr.db['aadhaars']
        
        # Count documents in each collection
        total_scammers = scammers_collection.count_documents({})
        total_upi_ids = upi_ids_collection.count_documents({})
        total_phones = phones_collection.count_documents({})
        total_urls = urls_collection.count_documents({})
        total_bank_accounts = bank_accounts_collection.count_documents({})
        total_emails = emails_collection.count_documents({})
        total_pan_cards = pan_cards_collection.count_documents({})
        total_aadhaars = aadhaars_collection.count_documents({})
        
        print("Checking MongoDB scammer tracking system status...")
        print(f"Number of scammers in MongoDB: {total_scammers}")
        print(f"Number of UPI IDs in MongoDB: {total_upi_ids}")
        print(f"Number of phone numbers in MongoDB: {total_phones}")
        print(f"Number of URLs in MongoDB: {total_urls}")
        print(f"Number of bank accounts in MongoDB: {total_bank_accounts}")
        print(f"Number of emails in MongoDB: {total_emails}")
        print(f"Number of PAN cards in MongoDB: {total_pan_cards}")
        print(f"Number of Aadhaar numbers in MongoDB: {total_aadhaars}")
        
        if total_scammers > 0:
            print("\nMongoDB Scammer database contents (first 5):")
            for i, scammer in enumerate(scammers_collection.find().limit(5)):
                print(f"  {i+1}. {scammer.get('scammer_id', 'Unknown')} - {scammer.get('total_conversations', 0)} conversations")
                print(f"     UPI IDs: {len(scammer.get('upi_ids', []))}")
                print(f"     Phones: {len(scammer.get('phones', []))}")
                print(f"     URLs: {len(scammer.get('urls', []))}")
                print(f"     Bank Accounts: {len(scammer.get('bank_accounts', []))}")
                print(f"     Created: {scammer.get('created_at', 'Unknown')}")
        
        if total_upi_ids > 0:
            print(f"\nFirst 5 UPI IDs in database:")
            for i, upi in enumerate(upi_ids_collection.find().limit(5)):
                print(f"  {i+1}. {upi.get('value', 'Unknown')} - Scammer: {upi.get('scammer_id', 'Unknown')}")
        
        if total_urls > 0:
            print(f"\nFirst 5 URLs in database:")
            for i, url in enumerate(urls_collection.find().limit(5)):
                print(f"  {i+1}. {url.get('value', 'Unknown')} - Scammer: {url.get('scammer_id', 'Unknown')}")
                
    except Exception as e:
        print(f"Error checking MongoDB status: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_mongodb_status()