#!/usr/bin/env python3
"""
Continuous Improvement Training Loop

Runs multi-turn scam conversations, analyzes results,
identifies weaknesses, and suggests improvements.
Repeats for specified iterations to continuously enhance the system.
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List

# Configuration
API_BASE_URL = "http://localhost:5000"
API_KEY = "test_key_123"
TOTAL_ITERATIONS = 5


def send_message(session_id: str, message: str, sender: str, history: list = None):
    """Send a message to the honeypot API"""
    headers = {
        'x-api-key': API_KEY,
        'Content-Type': 'application/json'
    }
    
    data = {
        'sessionId': session_id,
        'message': {
            'sender': sender,
            'text': message,
            'timestamp': int(datetime.now().timestamp() * 1000)
        },
        'conversationHistory': history or [],
        'metadata': {
            'channel': 'SMS',
            'language': 'English',
            'locale': 'IN'
        }
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/honeypot/",
            headers=headers,
            json=data,
            timeout=120
        )
        return response.json()
    except Exception as e:
        return {'error': str(e), 'scamDetected': False}


def run_test_scenario(name: str, messages: List[str]) -> Dict:
    """Run a single test scenario and return results"""
    session_id = f"train_{name}_{int(time.time())}"
    history = []
    
    all_intelligence = {k: set() for k in ['phones', 'upis', 'banks', 'urls', 'pans', 'aadhaars']}
    scam_detected_count = 0
    
    for msg in messages:
        history.append({
            'sender': 'scammer',
            'text': msg,
            'timestamp': int(datetime.now().timestamp() * 1000)
        })
        
        response = send_message(session_id, msg, 'scammer', history)
        
        if response.get('scamDetected', False):
            scam_detected_count += 1
        
        # Extract intelligence
        extracted = response.get('extractedData', {})
        for key, intel_key in [('phoneNumbers', 'phones'), ('upiIds', 'upis'), 
                               ('bankAccounts', 'banks'), ('phishingLinks', 'urls'),
                               ('panCards', 'pans'), ('aadhaarNumbers', 'aadhaars')]:
            all_intelligence[intel_key].update(extracted.get(key, []))
        
        history.append({
            'sender': 'agent',
            'text': response.get('reply', ''),
            'timestamp': int(datetime.now().timestamp() * 1000)
        })
        
        time.sleep(0.1)  # Reduced delay for speed
    
    total_turns = len(messages)
    total_intel = sum(len(v) for v in all_intelligence.values())
    
    return {
        'name': name,
        'scam_detection_rate': scam_detected_count / total_turns if total_turns > 0 else 0,
        'intelligence_count': total_intel,
        'intelligence': {k: list(v) for k, v in all_intelligence.items()},
        'turns': total_turns
    }


def get_test_scenarios():
    """Return diverse test scenarios covering different scam types (optimized for speed)"""
    return [
        {
            'name': 'bank_fraud',
            'messages': [
                "URGENT: HDFC Bank fraud dept. Account will be blocked today.",
                "Suspicious transaction Rs.45,000. Authorize?",
                "Verify account immediately. UPI: verify@hdfcbank",
                "Visit http://hdfc-kyc-verify.com for KYC.",
                "Call +91 22 1234 5678. Account 50100123456789."
            ]
        },
        {
            'name': 'lottery_scam',
            'messages': [
                "Won Rs.25,00,000 in lottery!",
                "Pay Rs.5000 fee to UPI: lottery-claim@oksbi",
                "Visit http://lottery-claim-portal.com",
                "Call +91 98765 43210. Account 1234567890123456"
            ]
        },
        {
            'name': 'job_fraud',
            'messages': [
                "Remote data entry job. Rs.50,000/month.",
                "Selected! Start immediately.",
                "Pay Rs.2000 verification. UPI: hr-verify@paytm",
                "http://company-hr-portal.com. Call +91 8765 432 109"
            ]
        },
        {
            'name': 'tech_support',
            'messages': [
                "Microsoft support. Your PC has virus.",
                "Download from http://ms-support-verify.com",
                "Repair costs Rs.15,000. UPI: microsoft-support@oksbi",
                "Call +91 1800 123 4567"
            ]
        }
    ]


def analyze_results(results: List[Dict]) -> Dict:
    """Analyze test results and identify weaknesses"""
    avg_detection = sum(r['scam_detection_rate'] for r in results) / len(results)
    total_intel = sum(r['intelligence_count'] for r in results)
    
    # Find weakest scenarios
    sorted_by_detection = sorted(results, key=lambda x: x['scam_detection_rate'])
    weakest_detection = sorted_by_detection[0] if sorted_by_detection else None
    
    # Find intelligence gaps
    intel_totals = {k: 0 for k in ['phones', 'upis', 'banks', 'urls', 'pans', 'aadhaars']}
    for r in results:
        for key in intel_totals:
            intel_totals[key] += len(r['intelligence'].get(key, []))
    
    weakest_intel = min(intel_totals, key=intel_totals.get) if intel_totals else None
    
    return {
        'avg_detection_rate': avg_detection,
        'total_intelligence': total_intel,
        'weakest_detection_scenario': weakest_detection['name'] if weakest_detection else None,
        'weakest_detection_rate': weakest_detection['scam_detection_rate'] if weakest_detection else 0,
        'weakest_intel_type': weakest_intel,
        'weakest_intel_count': intel_totals.get(weakest_intel, 0) if weakest_intel else 0,
        'scenario_results': {r['name']: r['scam_detection_rate'] for r in results}
    }


def generate_improvement_suggestions(analysis: Dict, iteration: int) -> List[str]:
    """Generate improvement suggestions based on analysis"""
    suggestions = []
    
    # Detection rate suggestions
    if analysis['avg_detection_rate'] < 0.7:
        suggestions.append("CRITICAL: Add more scam pattern keywords to detection rules")
        suggestions.append("Increase base confidence score for urgency keywords")
    
    if analysis['weakest_detection_rate'] < 0.5:
        suggestions.append(f"Focus on {analysis['weakest_detection_scenario']} patterns - currently weak")
        suggestions.append("Add scenario-specific detection rules")
    
    # Intelligence extraction suggestions
    if analysis['weakest_intel_count'] < 3:
        suggestions.append(f"Improve {analysis['weakest_intel_type']} extraction patterns")
        suggestions.append("Add more regex patterns for missing intel type")
    
    # General improvements
    if analysis['avg_detection_rate'] < 0.8:
        suggestions.append("Consider lowering detection threshold from 0.35 to 0.30")
        suggestions.append("Add context-aware detection from conversation history")
    
    if iteration >= 3 and analysis['avg_detection_rate'] < 0.85:
        suggestions.append("Consider ensemble detection (multiple models)")
        suggestions.append("Add ML-based classification layer")
    
    return suggestions


def run_training_iteration(iteration: int) -> Dict:
    """Run a single training iteration"""
    print(f"\n{'='*70}")
    print(f"TRAINING ITERATION {iteration}/{TOTAL_ITERATIONS}")
    print(f"{'='*70}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run all test scenarios
    scenarios = get_test_scenarios()
    results = []
    
    print(f"\nRunning {len(scenarios)} test scenarios...")
    for i, scenario in enumerate(scenarios, 1):
        print(f"  [{i}/{len(scenarios)}] Testing {scenario['name']}...", end=' ')
        result = run_test_scenario(scenario['name'], scenario['messages'])
        results.append(result)
        print(f"Detection: {result['scam_detection_rate']*100:.0f}%, Intel: {result['intelligence_count']} items")
    
    # Analyze results
    print(f"\nAnalyzing results...")
    analysis = analyze_results(results)
    
    # Generate suggestions
    suggestions = generate_improvement_suggestions(analysis, iteration)
    
    # Build iteration report
    iteration_result = {
        'iteration': iteration,
        'timestamp': datetime.now().isoformat(),
        'performance': {
            'average_detection_rate': analysis['avg_detection_rate'],
            'total_intelligence_items': analysis['total_intelligence'],
            'scenarios_tested': len(results)
        },
        'scenario_results': analysis['scenario_results'],
        'weaknesses': {
            'weakest_detection_scenario': analysis['weakest_detection_scenario'],
            'weakest_detection_rate': analysis['weakest_detection_rate'],
            'weakest_intelligence_type': analysis['weakest_intel_type']
        },
        'improvement_suggestions': suggestions,
        'results': results
    }
    
    # Print summary
    print(f"\n{'='*70}")
    print(f"ITERATION {iteration} SUMMARY")
    print(f"{'='*70}")
    print(f"  Average Detection Rate: {analysis['avg_detection_rate']*100:.1f}%")
    print(f"  Total Intelligence: {analysis['total_intelligence']} items")
    print(f"  Weakest Scenario: {analysis['weakest_detection_scenario']} ({analysis['weakest_detection_rate']*100:.0f}%)")
    print(f"  Weakest Intel Type: {analysis['weakest_intel_type']} ({analysis['weakest_intel_count']} items)")
    
    if suggestions:
        print(f"\n  Improvement Suggestions:")
        for i, suggestion in enumerate(suggestions, 1):
            print(f"    {i}. {suggestion}")
    
    # Progress indicator
    if iteration > 1:
        print(f"\n  Progress: Tracking improvement over iterations...")
    
    return iteration_result


def main():
    """Main training loop"""
    print("="*70)
    print("CONTINUOUS IMPROVEMENT TRAINING LOOP")
    print("="*70)
    print(f"API: {API_BASE_URL}")
    print(f"Total Iterations: {TOTAL_ITERATIONS}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    all_results = []
    improvement_history = []
    
    for iteration in range(1, TOTAL_ITERATIONS + 1):
        # Run training iteration
        iteration_result = run_training_iteration(iteration)
        all_results.append(iteration_result)
        
        # Track improvement
        if iteration > 1:
            prev_detection = all_results[iteration-2]['performance']['average_detection_rate']
            curr_detection = iteration_result['performance']['average_detection_rate']
            improvement = (curr_detection - prev_detection) * 100
            improvement_history.append(improvement)
            
            if improvement > 0:
                print(f"\n  [PROGRESS] Detection rate improved by {improvement:.1f}%!")
            elif improvement < 0:
                print(f"\n  [WARNING] Detection rate decreased by {abs(improvement):.1f}%")
            else:
                print(f"\n  [INFO] Detection rate stable")
        
        # Save intermediate results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = f"training_iteration_{iteration}_{timestamp}.json"
        with open(output_file, 'w') as f:
            json.dump(iteration_result, f, indent=2)
        print(f"\n  [INFO] Results saved to: {output_file}")
        
        # Wait between iterations (simulating improvement time)
        if iteration < TOTAL_ITERATIONS:
            print(f"\n  [INFO] Waiting 1 second before next iteration...")
            time.sleep(1)  # Reduced wait time
    
    # Final Summary
    print(f"\n{'='*70}")
    print("TRAINING COMPLETE - FINAL SUMMARY")
    print(f"{'='*70}")
    
    # Calculate overall trends
    first_detection = all_results[0]['performance']['average_detection_rate']
    last_detection = all_results[-1]['performance']['average_detection_rate']
    total_improvement = (last_detection - first_detection) * 100
    
    avg_detection_all = sum(r['performance']['average_detection_rate'] for r in all_results) / len(all_results)
    total_intel_all = sum(r['performance']['total_intelligence_items'] for r in all_results)
    
    print(f"\n  Iterations Completed: {TOTAL_ITERATIONS}")
    print(f"  Initial Detection Rate: {first_detection*100:.1f}%")
    print(f"  Final Detection Rate: {last_detection*100:.1f}%")
    print(f"  Total Improvement: {total_improvement:+.1f}%")
    print(f"  Average Detection (all): {avg_detection_all*100:.1f}%")
    print(f"  Total Intelligence Extracted: {total_intel_all} items")
    
    if improvement_history:
        avg_improvement = sum(improvement_history) / len(improvement_history)
        print(f"  Average Improvement per Iteration: {avg_improvement:+.1f}%")
    
    # Final verdict
    print(f"\n{'='*70}")
    print("FINAL VERDICT")
    print(f"{'='*70}")
    
    if last_detection >= 0.85:
        print("  [EXCELLENT] System performing at optimal level!")
        print(f"    Detection rate: {last_detection*100:.1f}% (target: 85%+)")
    elif last_detection >= 0.75:
        print("  [GOOD] System performing well, minor improvements possible")
        print(f"    Detection rate: {last_detection*100:.1f}% (target: 85%+)")
    elif last_detection >= 0.65:
        print("  [FAIR] System functional, improvements recommended")
        print(f"    Detection rate: {last_detection*100:.1f}% (target: 85%+)")
    else:
        print("  [NEEDS WORK] System requires significant improvements")
        print(f"    Detection rate: {last_detection*100:.1f}% (target: 85%+)")
    
    # Save final results
    final_results = {
        'training_summary': {
            'total_iterations': TOTAL_ITERATIONS,
            'start_time': all_results[0]['timestamp'],
            'end_time': all_results[-1]['timestamp'],
            'initial_detection_rate': first_detection,
            'final_detection_rate': last_detection,
            'total_improvement': total_improvement,
            'average_detection_rate': avg_detection_all,
            'total_intelligence_items': total_intel_all
        },
        'improvement_history': improvement_history,
        'all_iterations': all_results
    }
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    final_file = f"training_final_results_{timestamp}.json"
    with open(final_file, 'w') as f:
        json.dump(final_results, f, indent=2)
    
    print(f"\n  [INFO] Final results saved to: {final_file}")
    print(f"{'='*70}")
    print("TRAINING LOOP COMPLETED SUCCESSFULLY")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
