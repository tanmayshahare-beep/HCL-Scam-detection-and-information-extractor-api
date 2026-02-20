"""
Enhanced Intelligence Extractor
Improved patterns for better extraction of scam intelligence
"""
import re
from typing import List, Dict


class EnhancedIntelligenceExtractor:
    """Enhanced extractor with improved regex patterns for Indian scam context"""
    
    # Comprehensive UPI patterns - more domains
    UPI_DOMAINS = [
        'ybl', 'paytm', 'phonepe', 'gpay', 'oksbi', 'okhdfcbank', 'okicici', 
        'okaxis', 'axl', 'upi', 'airtel', 'freecharge', 'mobikwik', 'ibl',
        'apl', 'csb', 'dbs', 'idfc', 'kvb', 'rbl', 'scbl', 'yesbank'
    ]
    
    # Enhanced patterns
    PATTERNS = {
        # URLs - more comprehensive
        'url': r'https?://[^\s<>"\')\]]+|www\.[^\s<>"\')\]]+',
        
        # UPI - specific domains first
        'upi_specific': r'\b[\w\.\-]+@(' + '|'.join(UPI_DOMAINS) + r')\b',
        
        # UPI - generic pattern for custom domains
        'upi_generic': r'\b[\w\.\-]+@[\w\-]+\.[a-z]{2,}\b',
        
        # Phone numbers - multiple formats including spaced
        'phone_intl': r'\+91[\s\-]?[6-9]\d{9}',
        'phone_intl_spaced': r'\+91\s*\d{5}\s*\d{5}',  # +91 98765 43210
        'phone_domestic': r'\b[6-9]\d{9}\b',
        'phone_with_zero': r'\b0[1-9]\d{9,10}\b',
        'phone_spaced_domestic': r'\b\d{5}\s+\d{5}\b',  # 98765 43210
        
        # Bank accounts - Indian format with bank-specific patterns
        # SBI: 11 digits (typically starting with 2), may appear as 17 digits with leading zeros
        'bank_sbi_11': r'\b2\d{10}\b',  # SBI 11 digits starting with 2
        'bank_sbi_17': r'\b0{6}\d{11}\b',  # SBI 17 digits with leading zeros
        # HDFC: 14 digits (typically starts with 0)
        'bank_hdfc_14': r'\b0\d{13}\b',  # HDFC 14 digits starting with 0
        # ICICI: 12 digits
        'bank_icici_12': r'\b\d{12}\b',  # ICICI 12 digits
        # BOI: 15 digits (4 branch + 4 type + 7 account)
        'bank_boi_15': r'\b\d{15}\b',  # BOI 15 digits
        # Indian Bank: 9-17 digits (BaNCS system, random)
        'bank_indian_9to17': r'\b[1-9]\d{8,16}\b',  # 9-17 digits
        # General format: 16-digit (4x4)
        'bank_16digit': r'\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b',
        
        # IFSC codes
        'ifsc': r'\b[A-Z]{4}0[A-Z0-9]{6}\b',
        
        # PAN cards
        'pan': r'\b[A-Z]{5}\d{4}[A-Z]{1}\b',
        
        # Aadhaar - 12 digits with separators (NOT continuous)
        'aadhaar': r'\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b',  # XXXX XXXX XXXX
        
        # Email
        'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        
        # Amount indicators (for context)
        'amount': r'₹\s*[\d,]+|\bRs\.?\s*[\d,]+\b|\b\d+\s*(crore|lakh|thousand)\b',
    }
    
    def __init__(self):
        # Compile patterns
        self.compiled = {}
        for name, pattern in self.PATTERNS.items():
            self.compiled[name] = re.compile(pattern, re.IGNORECASE)
    
    def extract_all(self, text: str) -> Dict[str, List[str]]:
        """Extract all intelligence from text"""
        result = {
            'urls': [],
            'upi_ids': [],
            'phones': [],
            'bank_accounts': [],
            'ifsc_codes': [],
            'pan_cards': [],
            'aadhaars': [],
            'emails': [],
            'amounts': []
        }
        
        # Extract URLs
        result['urls'] = list(set(self.compiled['url'].findall(text)))
        
        # Extract UPI IDs - specific first
        specific_upis = set(self.compiled['upi_specific'].findall(text))
        # Handle tuple results from groups
        specific_upis_clean = set()
        for match in re.finditer(self.compiled['upi_specific'], text):
            specific_upis_clean.add(match.group())
        
        # Generic UPI (excluding emails and URLs)
        generic_upis = set()
        # Invalid UPI usernames (generic words, not actual UPI IDs)
        invalid_usernames = ['your', 'my', 'the', 'a', 'an', 'this', 'that', 'what', 'which', 'their', 'our', 'his', 'her']
        
        for match in re.finditer(self.compiled['upi_generic'], text):
            upi = match.group()
            # Skip if it's an email
            if '@' in upi and '.' in upi.split('@')[1]:
                domain_part = upi.split('@')[1]
                if '.' in domain_part and len(domain_part.split('.')) >= 2:
                    # Could be email, check if it looks like UPI
                    if any(upi.endswith('@' + domain) for domain in self.UPI_DOMAINS):
                        generic_upis.add(upi)
                    elif 'upi' in domain_part or 'pay' in domain_part:
                        generic_upis.add(upi)
            else:
                # Check if username is a generic word (not a valid UPI)
                parts = upi.split('@')
                if len(parts) == 2:
                    username = parts[0].lower()
                    # Skip if username is a generic word
                    if username in invalid_usernames:
                        continue
                    # Also check if username contains only common words
                    if username in ['my', 'your', 'the', 'his', 'her', 'our', 'their', 'what', 'which', 'this', 'that']:
                        continue
                generic_upis.add(upi)
        
        result['upi_ids'] = list(specific_upis_clean | generic_upis)
        
        # Extract phone numbers - multiple patterns
        phones = set()
        for pattern in ['phone_intl', 'phone_intl_spaced', 'phone_domestic', 'phone_spaced_domestic']:
            for match in self.compiled[pattern].findall(text):
                # Clean and normalize
                phone = re.sub(r'[\s\-]', '', str(match))
                if len(phone) == 10:
                    phone = '+91' + phone
                elif len(phone) == 12 and phone.startswith('91'):
                    phone = '+' + phone
                phones.add(phone)
        result['phones'] = list(phones)
        
        # Extract bank accounts - Indian bank-specific patterns
        banks = set()
        
        # SBI: 11 digits starting with 2
        for match in self.compiled['bank_sbi_11'].findall(text):
            banks.add(match)
        
        # SBI: 17 digits with leading zeros
        for match in self.compiled['bank_sbi_17'].findall(text):
            clean = re.sub(r'[^\d]', '', match)
            if len(clean) == 17:
                banks.add(clean)
        
        # HDFC: 14 digits starting with 0
        for match in self.compiled['bank_hdfc_14'].findall(text):
            # Validate: shouldn't look like phone
            if not match.startswith(('6','7','8','9')):
                banks.add(match)
        
        # ICICI: 12 digits (but NOT Aadhaar format)
        for match in self.compiled['bank_icici_12'].findall(text):
            # Check context - if it has separators, it's Aadhaar not ICICI
            if ' ' not in match and '-' not in match:
                if not match.startswith(('6','7','8','9')):  # Not a phone
                    banks.add(match)
        
        # BOI: 15 digits
        for match in self.compiled['bank_boi_15'].findall(text):
            if not match.startswith(('6','7','8','9')):  # Not a phone
                banks.add(match)
        
        # Indian Bank: 9-17 digits (BaNCS)
        for match in self.compiled['bank_indian_9to17'].findall(text):
            clean_match = str(match)
            # Skip phone patterns
            if len(clean_match) == 10 and clean_match[0] in '6789':
                continue
            if clean_match.startswith('91'):
                continue
            # Skip if has separators (likely Aadhaar)
            if len(clean_match) == 12 and (' ' in match or '-' in match):
                continue
            banks.add(clean_match)
        
        # General 16-digit format (4x4)
        for match in self.compiled['bank_16digit'].findall(text):
            clean = re.sub(r'[\s\-]', '', match)
            if len(clean) == 16:
                banks.add(clean)
        
        result['bank_accounts'] = list(banks)
        
        # Extract IFSC
        result['ifsc_codes'] = list(set(self.compiled['ifsc'].findall(text)))
        
        # Extract PAN
        result['pan_cards'] = list(set(self.compiled['pan'].findall(text)))
        
        # Extract Aadhaar (12 digits with separators - NOT continuous)
        aadhaars = set()
        for match in self.compiled['aadhaar'].findall(text):
            clean = re.sub(r'[\s\-]', '', match)
            # Validate: exactly 12 digits
            if len(clean) == 12:
                # NOT a phone number: phones start with +91 or are 10 digits starting with 6-9
                if clean.startswith('91'):
                    # This is likely a phone number with country code, not Aadhaar
                    continue
                # Check if last 10 digits look like a phone (starting with 6-9)
                if len(clean) >= 10 and clean[-10] in '6789':
                    # Could be phone, skip to avoid false positive
                    continue
                # Aadhaar is typically written with separators (XXXX XXXX XXXX)
                # If it's continuous 12 digits without separators, it's more likely a bank account
                if ' ' not in match and '-' not in match:
                    # Continuous 12 digits - could be bank account, skip
                    continue
                aadhaars.add(match)
        result['aadhaars'] = list(aadhaars)
        
        # Extract emails (excluding UPIs)
        emails = set()
        for match in self.compiled['email'].findall(text):
            # Skip if it's a UPI
            if any(match.endswith('@' + domain) for domain in self.UPI_DOMAINS):
                continue
            emails.add(match)
        result['emails'] = list(emails)
        
        # Extract amounts
        result['amounts'] = list(set(self.compiled['amount'].findall(text)))
        
        return result
    
    def extract_from_conversation(self, messages: List[Dict]) -> Dict[str, List[str]]:
        """Extract from entire conversation"""
        combined = {
            'urls': set(),
            'upi_ids': set(),
            'phones': set(),
            'bank_accounts': set(),
            'ifsc_codes': set(),
            'pan_cards': set(),
            'aadhaars': set(),
            'emails': set(),
            'amounts': set()
        }
        
        for msg in messages:
            text = msg.get('text', '') if isinstance(msg, dict) else str(msg)
            extracted = self.extract_all(text)
            for key in combined:
                combined[key].update(extracted.get(key, []))
        
        # Convert sets to lists
        return {k: list(v) for k, v in combined.items()}


# Singleton instance
enhanced_extractor = EnhancedIntelligenceExtractor()
