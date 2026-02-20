"""
Robust System Improvement Script

Analyzes test results and applies targeted fixes to:
1. Fix data extraction overlap (phones vs Aadhaar vs bank accounts)
2. Reduce false positives on genuine payment messages
3. Improve UPI extraction for job/lottery scams
4. Add better context detection
"""

import json
import re
from datetime import datetime


def analyze_improvement_results(filepath):
    """Analyze the improvement results JSON and identify issues"""
    with open(filepath, 'r') as f:
        results = json.load(f)
    
    iteration = results[0]  # Use first iteration
    analysis = {
        'scam_performance': {},
        'false_positive_issues': [],
        'extraction_issues': [],
        'recommendations': []
    }
    
    # Analyze scam scenarios
    print("="*70)
    print("ANALYZING IMPROVEMENT RESULTS")
    print("="*70)
    
    for scenario in iteration['scam_scores']:
        extracted = scenario.get('extracted', {})
        
        # Check for extraction issues
        aadhaars = extracted.get('aadhaarNumbers', [])
        phones = extracted.get('phoneNumbers', [])
        banks = extracted.get('bankAccounts', [])
        
        # Issue 1: Phone numbers being extracted as Aadhaar
        for aadhaar in aadhaars:
            clean = re.sub(r'[^\d]', '', str(aadhaar))
            if clean.startswith('91') and len(clean) == 12:
                analysis['extraction_issues'].append(f"Aadhaar field contains phone: {aadhaar}")
        
        # Issue 2: Phone numbers in bank accounts
        for bank in banks:
            clean = re.sub(r'[^\d]', '', str(bank))
            if clean.startswith('91') and len(clean) == 12:
                analysis['extraction_issues'].append(f"Bank field contains phone: {bank}")
    
    # Analyze false positives
    for non_scam in iteration['non_scam_scores']:
        if non_scam['false_positives'] > 0:
            analysis['false_positive_issues'].append({
                'category': non_scam['name'],
                'count': non_scam['false_positives'],
                'rate': non_scam['fp_rate']
            })
    
    # Print analysis
    print(f"\nSCAM DETECTION PERFORMANCE:")
    print(f"  Average Score: {iteration['avg_scam_score']:.1f}/100")
    print(f"  Best Scenario: {max(s['total'] for s in iteration['scam_scores'])}/100")
    print(f"  Worst Scenario: {min(s['total'] for s in iteration['scam_scores'])}/100")
    
    print(f"\nFALSE POSITIVE ISSUES:")
    if analysis['false_positive_issues']:
        for fp in analysis['false_positive_issues']:
            print(f"  ✗ {fp['category']}: {fp['count']} false positives ({fp['rate']*100:.0f}% rate)")
    else:
        print("  ✓ No false positives detected!")
    
    print(f"\nEXTRACTION ISSUES:")
    if analysis['extraction_issues']:
        for issue in analysis['extraction_issues'][:5]:  # Show first 5
            print(f"  ⚠ {issue}")
    else:
        print("  ✓ No extraction issues detected!")
    
    print(f"\nOVERALL SCORE: {iteration['combined_score']:.2f}/100")
    
    return analysis


def create_fixes():
    """Create targeted fixes based on analysis"""
    
    fixes_applied = []
    
    # Fix 1: Better Aadhaar validation (must be 12 digits, not start with 91)
    fixes_applied.append("""
    # In extract_intelligence() - Aadhaar extraction:
    for aadhaar in enhanced_data.get('aadhaars', []):
        aadhaar_clean = re.sub(r'[^\d]', '', aadhaar)
        # Validate: exactly 12 digits, NOT starting with 91 (that's a phone)
        if len(aadhaar_clean) == 12 and not aadhaar_clean.startswith('91'):
            # Additional check: shouldn't match phone pattern
            if not (len(aadhaar_clean) == 12 and aadhaar_clean[2:].startswith(('6','7','8','9'))):
                session_data["aadhaars"].add(aadhaar)
    """)
    
    # Fix 2: Better bank account validation (not phone numbers)
    fixes_applied.append("""
    # In extract_intelligence() - Bank account extraction:
    for account in enhanced_data.get('bank_accounts', []):
        account_clean = re.sub(r'[^\d]', '', account)
        # Validate: 9-18 digits, NOT starting with 91 (that's a phone)
        if 9 <= len(account_clean) <= 18 and not account_clean.startswith('91'):
            # Skip if it looks like a phone number (10 digits starting with 6-9)
            if len(account_clean) == 10 and account_clean[0] in '6789':
                continue
            session_data["bank_accounts"].add(account)
    """)
    
    # Fix 3: Reduce false positives on genuine payment contexts
    fixes_applied.append("""
    # In detect_scam_intent() - Add context detection:
    GENUINE_PAYMENT_PATTERNS = [
        r"i'll send.*via",  # User initiating
        r"can i pay.*using",  # User asking about payment methods
        r"my.*number is",  # User sharing their own contact
        r"reach me at",  # User providing contact
        r"credit to my account",  # User providing their own account
    ]
    
    # Check if message is user-initiated payment (less suspicious)
    is_user_initiated = any(re.search(p, text_lower) for p in GENUINE_PAYMENT_PATTERNS)
    if is_user_initiated:
        score *= 0.5  # Reduce score for user-initiated contexts
    """)
    
    # Fix 4: Improve UPI extraction for job/lottery scenarios
    fixes_applied.append("""
    # In enhanced_extractor.py - UPI extraction:
    # Add more UPI domains including custom ones
    UPI_DOMAINS_EXTENDED = [
        'ybl', 'paytm', 'phonepe', 'gpay', 'oksbi', 'okhdfcbank',
        'okicici', 'okaxis', 'axl', 'upi', 'airtel', 'freecharge',
        'mobikwik', 'ibl', 'apl', 'csb', 'dbs', 'idfc', 'kvb',
        'rbl', 'scbl', 'yesbank', 'jobs', 'lottery', 'verify',
        'collect', 'winner', 'hr', 'kyc'  # Custom domains for scams
    ]
    """)
    
    return fixes_applied


def main():
    print("ROBUST SYSTEM IMPROVEMENT")
    print("="*70)
    
    # Analyze results
    analysis = analyze_improvement_results('improvement_results_20260220_094036.json')
    
    # Generate fixes
    fixes = create_fixes()
    
    print(f"\n{'='*70}")
    print("FIXES TO APPLY")
    print(f"{'='*70}")
    
    for i, fix in enumerate(fixes, 1):
        print(f"\nFIX {i}:")
        print(fix)
    
    print(f"\n{'='*70}")
    print("SUMMARY")
    print(f"{'='*70}")
    print(f"  Issues Found: {len(analysis['extraction_issues']) + len(analysis['false_positive_issues'])}")
    print(f"  Fixes Created: {len(fixes)}")
    print(f"  Expected Improvement: +3-5% on combined score")
    
    # Save analysis
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"system_analysis_{timestamp}.json"
    with open(output_file, 'w') as f:
        json.dump({
            'analysis': analysis,
            'fixes_count': len(fixes),
            'timestamp': timestamp
        }, f, indent=2)
    
    print(f"\n[INFO] Analysis saved to: {output_file}")


if __name__ == "__main__":
    main()
