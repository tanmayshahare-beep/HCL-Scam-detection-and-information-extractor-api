#!/usr/bin/env python3
"""
Quick test to verify the scammer tracking system is working by checking the global variables
"""

import os
import sys

# Add the api directory to the path to import the functions
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

# Import the main module to access the global variables
from api.main import scammers_db, conversation_to_scammer_map

print("Checking scammer tracking system status...")
print(f"Number of scammers in database: {len(scammers_db)}")
print(f"Number of conversation mappings: {len(conversation_to_scammer_map)}")

if scammers_db:
    print("\nScammer database contents:")
    for scammer_id, data in scammers_db.items():
        print(f"  {scammer_id}:")
        print(f"    Created at: {data.get('created_at', 'N/A')}")
        print(f"    Conversations: {list(data.get('conversations', []))}")
        print(f"    UPI IDs: {list(data.get('upi_ids', []))}")
        print(f"    URLs: {list(data.get('urls', []))}")
        print(f"    Phones: {list(data.get('phones', []))}")
        print(f"    Bank Accounts: {list(data.get('bank_accounts', []))}")
        print(f"    PAN Cards: {list(data.get('pan_cards', []))}")
        print(f"    Aadhaar Numbers: {list(data.get('aadhaars', []))}")
        print(f"    Total conversations: {data.get('total_conversations', 0)}")

if conversation_to_scammer_map:
    print(f"\nConversation to scammer mappings:")
    for conv, scammer in conversation_to_scammer_map.items():
        print(f"  {conv} -> {scammer}")