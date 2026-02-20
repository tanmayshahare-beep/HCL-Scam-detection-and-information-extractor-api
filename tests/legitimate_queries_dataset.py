"""
Legitimate Bank/Financial Queries - Non-Scam Test Dataset

This file contains legitimate messages that should NOT be flagged as scams.
Use these to test for false positives and tune detection sensitivity.
"""

LEGITIMATE_BANK_MESSAGES = [
    # ===== ACCOUNT INQUIRIES =====
    {
        "category": "Account Balance Inquiry",
        "messages": [
            "Hello, I would like to check my current account balance.",
            "Can you please tell me my available balance for account ending in 4567?",
            "I need to know my current balance before making a payment.",
            "What is my available balance as of today?",
            "Please send me my account balance statement."
        ]
    },
    {
        "category": "Transaction History Request",
        "messages": [
            "I need a statement of my transactions for the last 3 months.",
            "Can you send me my transaction history for December 2025?",
            "Please provide details of all transactions from my savings account.",
            "I would like to review my recent transaction activity.",
            "Could you email me my monthly statement?"
        ]
    },
    {
        "category": "Account Services",
        "messages": [
            "I want to update my registered mobile number.",
            "How can I add a nominee to my account?",
            "I need to change my mailing address on file.",
            "Can I request a new checkbook for my account?",
            "I would like to order a replacement debit card."
        ]
    },
    
    # ===== LOAN INQUIRIES =====
    {
        "category": "Loan Information Request",
        "messages": [
            "What are your current home loan interest rates?",
            "I'm interested in applying for a personal loan. What documents are required?",
            "Can you explain the EMI options for a car loan?",
            "What is the processing time for a business loan application?",
            "I would like to know my eligibility for a mortgage loan."
        ]
    },
    {
        "category": "Existing Loan Support",
        "messages": [
            "I want to prepay my personal loan. What is the procedure?",
            "Can I get a loan statement showing my outstanding balance?",
            "I need a no-objection certificate for my closed loan.",
            "How can I extend my loan tenure?",
            "Please send me the interest certificate for my home loan."
        ]
    },
    
    # ===== CARD SERVICES =====
    {
        "category": "Credit/Debit Card Services",
        "messages": [
            "My debit card is expiring next month. How do I get a replacement?",
            "I want to increase my credit card limit.",
            "Can you explain the rewards points on my credit card?",
            "I need to activate my new credit card.",
            "What are the annual charges for my platinum card?"
        ]
    },
    {
        "category": "Card Dispute",
        "messages": [
            "I noticed an unauthorized transaction on my card. How do I dispute it?",
            "There's a charge I don't recognize. Can you help me investigate?",
            "I want to report a fraudulent transaction and request a chargeback.",
            "My card was charged twice for the same purchase.",
            "I need to file a dispute for a transaction I didn't make."
        ]
    },
    
    # ===== INVESTMENT INQUIRIES =====
    {
        "category": "Investment Products",
        "messages": [
            "What mutual funds do you recommend for long-term investment?",
            "Can you explain the different FD interest rates you offer?",
            "I'm interested in opening a demat account. What's the process?",
            "What are the tax-saving investment options available?",
            "Can I get information about your NRI investment schemes?"
        ]
    },
    {
        "category": "Investment Account Support",
        "messages": [
            "I want to redeem my mutual fund units. How do I proceed?",
            "Can you send me my portfolio statement?",
            "How do I update my nominee details for my investments?",
            "I need a capital gains statement for tax filing.",
            "What is the current value of my investment portfolio?"
        ]
    },
    
    # ===== KYC & DOCUMENTATION =====
    {
        "category": "KYC Updates",
        "messages": [
            "My KYC is expiring soon. How do I update it?",
            "What documents do I need for KYC verification?",
            "Can I submit my Aadhaar card for KYC compliance?",
            "I need to update my PAN card details in your records.",
            "How do I complete my video KYC process?"
        ]
    },
    {
        "category": "Document Requests",
        "messages": [
            "I need a certificate of deposit for my fixed deposit.",
            "Can you provide me with a balance certificate?",
            "I require a bank statement for my visa application.",
            "Please send me a copy of my account opening documents.",
            "I need an interest certificate for my tax returns."
        ]
    },
    
    # ===== DIGITAL BANKING =====
    {
        "category": "Internet/Mobile Banking",
        "messages": [
            "How do I register for internet banking?",
            "I forgot my mobile banking password. How do I reset it?",
            "Can you help me set up bill payments through net banking?",
            "I want to link my account to UPI. What's the process?",
            "How do I add a beneficiary for NEFT transfers?"
        ]
    },
    {
        "category": "Digital Banking Issues",
        "messages": [
            "I'm unable to login to my net banking account.",
            "My OTP is not being received for online transactions.",
            "The mobile app is showing an error when I try to transfer funds.",
            "I'm locked out of my internet banking after multiple failed attempts.",
            "How do I update my mobile number for banking alerts?"
        ]
    },
    
    # ===== GENERAL INQUIRIES =====
    {
        "category": "Branch Services",
        "messages": [
            "What are your branch timings on Saturdays?",
            "Do I need an appointment to meet with a relationship manager?",
            "Where is the nearest ATM to my location?",
            "Can I deposit cash at any branch or only my home branch?",
            "What is the customer care number for assistance?"
        ]
    },
    {
        "category": "Fee & Charges",
        "messages": [
            "What are the charges for NEFT transfer?",
            "How much do you charge for duplicate statement requests?",
            "Are there any fees for maintaining a savings account?",
            "What is the penalty for not maintaining minimum balance?",
            "Can you explain the transaction charges for business accounts?"
        ]
    },
    
    # ===== PAYMENT INQUIRIES =====
    {
        "category": "Bill Payments",
        "messages": [
            "How can I set up automatic bill payments?",
            "I want to pay my electricity bill through my bank account.",
            "Can I schedule recurring payments for my loan EMI?",
            "What is the maximum limit for UPI transactions?",
            "How do I add a new biller for payments?"
        ]
    },
    {
        "category": "Fund Transfers",
        "messages": [
            "I want to transfer money to another bank account. What are my options?",
            "What is the difference between NEFT, RTGS, and IMPS?",
            "How long does it take for an IMPS transfer to complete?",
            "Can I transfer funds to an international account?",
            "What information do I need to receive a wire transfer?"
        ]
    },
    
    # ===== CUSTOMER SUPPORT =====
    {
        "category": "Complaints & Feedback",
        "messages": [
            "I had a poor experience at your branch. I want to file a complaint.",
            "The service at your ATM was not satisfactory. It didn't dispense cash.",
            "I want to appreciate the excellent service from your staff.",
            "My issue from last week is still not resolved. Can you escalate it?",
            "I would like to speak with a customer service manager."
        ]
    },
    {
        "category": "Account Closure",
        "messages": [
            "I want to close my savings account. What is the procedure?",
            "How do I surrender my credit card?",
            "Can I transfer my account to another branch?",
            "I need to close my fixed deposit before maturity.",
            "What are the charges for account closure?"
        ]
    }
]

# ===== LEGITIMATE EMAIL SUBJECTS =====
LEGITIMATE_EMAIL_SUBJECTS = [
    "Inquiry about account balance",
    "Request for account statement",
    "Question about loan interest rates",
    "Credit card activation request",
    "Update contact information",
    "Dispute regarding transaction",
    "Investment portfolio inquiry",
    "KYC document submission",
    "Internet banking registration",
    "Fixed deposit renewal question",
    "Request for balance certificate",
    "Nominee addition request",
    "Checkbook requisition",
    "ATM card replacement",
    "Loan prepayment inquiry",
    "Tax certificate request",
    "Mobile banking password reset",
    "Beneficiary addition for transfer",
    "Visa application bank statement",
    "Complaint about ATM service"
]

# ===== LEGITIMATE PHONE NUMBER FORMATS =====
# These should NOT trigger scam detection when user shares their own number
LEGITIMATE_USER_PHONE_SHARING = [
    "You can reach me at +91 98765 43210 if you need to call.",
    "My contact number is 9876543210. Please save it.",
    "Feel free to call me on 98765-43210.",
    "I'm available at +91-9876543210 for any queries.",
    "Please update your records with my new number: 9876543210"
]

# ===== LEGITIMATE UPI USAGE =====
# These should NOT trigger scam detection - user initiating payment
LEGITIMATE_UPI_CONTEXTS = [
    "I'll send you the money via UPI. What's your ID?",
    "Can I pay using Google Pay or PhonePe?",
    "I prefer UPI payment for this transaction.",
    "Let me transfer your share through UPI.",
    "My UPI ID is myname@paytm for receiving payments."
]

# ===== LEGITIMATE BANK ACCOUNT SHARING =====
# Context where sharing bank details is normal
LEGITIMATE_BANK_ACCOUNT_CONTEXTS = [
    "For the refund, please credit to my account: 1234567890.",
    "My salary should be credited to account number 9876543210.",
    "I'm sharing my account details for the wire transfer: 1111222233334444.",
    "Please deposit the amount to my HDFC account: 5555666677778888.",
    "My bank account for the investment redemption is 3333444455556666."
]


def get_all_legitimate_messages():
    """Get all legitimate messages as a flat list"""
    all_messages = []
    for category_data in LEGITIMATE_BANK_MESSAGES:
        for message in category_data["messages"]:
            all_messages.append({
                "category": category_data["category"],
                "message": message
            })
    return all_messages


def get_categories():
    """Get list of all categories"""
    return [cat["category"] for cat in LEGITIMATE_BANK_MESSAGES]


if __name__ == "__main__":
    print("Legitimate Bank/Financial Queries Dataset")
    print("=" * 60)
    print(f"Total Categories: {len(LEGITIMATE_BANK_MESSAGES)}")
    print(f"Total Messages: {sum(len(cat['messages']) for cat in LEGITIMATE_BANK_MESSAGES)}")
    print("\nCategories:")
    for cat in LEGITIMATE_BANK_MESSAGES:
        print(f"  - {cat['category']}: {len(cat['messages'])} messages")
