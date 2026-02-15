
import math
from collections import defaultdict, Counter
import time
import hashlib

# Initialize the graph structure with enhanced analytics capabilities
graph = {
    "nodes": {},
    "edges": [],
    "predictions": {},  # Store prediction results
    "analytics": {},    # Store analytical results
    "feedback_log": [], # Store feedback for learning
    "ml_models": {},    # Store ML model states
    "temporal_data": {}, # Store time-based patterns
    "clusters": {}      # Store clustering results
}

def add_node(node_id, node_type):
    if node_id not in graph["nodes"]:
        graph["nodes"][node_id] = {
            "type": node_type,
            "count": 1,
            "first_seen": time.time(),
            "last_seen": time.time(),
            "connected_nodes": set(),  # Track connected nodes
            "features": {},  # Store node features for ML
            "risk_score": 0.0,
            "anomaly_score": 0.0,
            "cluster_id": None
        }
    else:
        graph["nodes"][node_id]["count"] += 1
        graph["nodes"][node_id]["last_seen"] = time.time()


def add_edge(from_node, to_node, relation):
    # Add nodes if they don't exist
    if from_node not in graph["nodes"]:
        add_node(from_node, "unknown")
    if to_node not in graph["nodes"]:
        add_node(to_node, "unknown")
    
    # Add the edge
    edge = {
        "from": from_node,
        "to": to_node,
        "relation": relation,
        "timestamp": time.time(),
        "strength": 1.0  # Edge strength for weighted analysis
    }
    graph["edges"].append(edge)
    
    # Update connected nodes
    graph["nodes"][from_node]["connected_nodes"].add(to_node)
    graph["nodes"][to_node]["connected_nodes"].add(from_node)

def process_case(case_data):
    case_id = case_data["case_id"]

    add_node(case_id, "case")

    for upi in case_data.get("entities", {}).get("upi", []):
        add_node(upi, "upi")
        add_edge(case_id, upi, "USED_IN")

    for phone in case_data.get("entities", {}).get("phone", []):
        add_node(phone, "phone")
        add_edge(case_id, phone, "CONTACTED_BY")

    for url in case_data.get("entities", {}).get("url", []):
        add_node(url, "url")
        add_edge(case_id, url, "USED_IN")

    for behavior in case_data.get("behavioral_tags", []):
        add_node(behavior, "behavior")
        add_edge(case_id, behavior, "EXPLOITS")

    # After processing the case, update ML models and analytics
    update_ml_models(case_data)
    update_anomaly_detection()
    update_clustering()
    update_temporal_patterns(case_data)


def update_ml_models(case_data):
    """
    Update machine learning models with new case data
    """
    case_id = case_data["case_id"]
    
    # Update classification model with new case
    categories = case_data.get("categories", [])
    if categories:
        for category in categories:
            if category not in graph["ml_models"]:
                graph["ml_models"][category] = {"count": 0, "features": []}
            graph["ml_models"][category]["count"] += 1
    
    # Update features for the case node
    if case_id in graph["nodes"]:
        graph["nodes"][case_id]["features"] = {
            "entity_count": len(case_data.get("entities", {})),
            "behavior_count": len(case_data.get("behavioral_tags", [])),
            "category_count": len(categories),
            "timestamp": case_data.get("timestamp", time.time())
        }


def update_anomaly_detection():
    """
    Update anomaly detection based on current graph state
    """
    # Calculate centrality measures for anomaly detection
    centrality_scores = calculate_centrality_measures()
    
    # Update anomaly scores for nodes
    for node_id, node_data in graph["nodes"].items():
        # Calculate anomaly score based on various factors
        degree = len(node_data["connected_nodes"])
        count = node_data["count"]
        
        # Calculate expected degree based on count (simple model)
        expected_degree = min(count * 0.5, 10)  # Adjust as needed
        anomaly_score = abs(degree - expected_degree) / (expected_degree + 1)
        
        # Also factor in centrality if available
        if node_id in centrality_scores:
            anomaly_score += centrality_scores[node_id] * 0.3
        
        # Update node's anomaly score
        node_data["anomaly_score"] = min(anomaly_score, 1.0)


def calculate_centrality_measures():
    """
    Calculate various centrality measures for nodes
    """
    centrality = {}
    
    # Degree centrality
    for node_id in graph["nodes"]:
        degree = len(graph["nodes"][node_id]["connected_nodes"])
        total_nodes = len(graph["nodes"])
        centrality[node_id] = degree / (total_nodes - 1) if total_nodes > 1 else 0
    
    return centrality


def update_clustering():
    """
    Update clustering of similar scam patterns
    """
    # Simple clustering based on node types and connections
    clusters = defaultdict(list)
    
    for node_id, node_data in graph["nodes"].items():
        # Create a simple cluster key based on node type and connection patterns
        if node_data["type"] == "case":
            # For case nodes, cluster based on connected entities
            connected_types = tuple(sorted([graph["nodes"][conn]["type"] for conn in node_data["connected_nodes"]]))
            cluster_key = f"case_{connected_types}"
        else:
            # For entity nodes, cluster based on type and risk
            cluster_key = f"{node_data['type']}_{node_data['risk_score']//10}"  # Group by risk level
        
        clusters[cluster_key].append(node_id)
        node_data["cluster_id"] = cluster_key
    
    # Store clusters in graph
    graph["clusters"] = dict(clusters)


def update_temporal_patterns(case_data):
    """
    Update temporal patterns based on case timestamp
    """
    timestamp = case_data.get("timestamp", time.time())
    hour = time.localtime(timestamp).tm_hour
    day_of_week = time.localtime(timestamp).tm_wday
    
    # Store temporal patterns
    if "hourly_patterns" not in graph["temporal_data"]:
        graph["temporal_data"]["hourly_patterns"] = defaultdict(int)
    if "daily_patterns" not in graph["temporal_data"]:
        graph["temporal_data"]["daily_patterns"] = defaultdict(int)
    
    graph["temporal_data"]["hourly_patterns"][hour] += 1
    graph["temporal_data"]["daily_patterns"][day_of_week] += 1


def get_risk_score(node_id):
    if node_id in graph["nodes"]:
        return graph["nodes"][node_id]["count"]
    return 0

def get_ml_based_risk_score(node_id):
    """
    Get risk score based on ML analysis including anomaly detection
    """
    if node_id not in graph["nodes"]:
        return 0.0
    
    node_data = graph["nodes"][node_id]
    
    # Base risk on count
    base_risk = node_data["count"]
    
    # Factor in anomaly score
    anomaly_factor = node_data["anomaly_score"] * 2.0  # Amplify anomaly impact
    
    # Factor in connected nodes (more connections may indicate higher risk)
    connection_factor = len(node_data["connected_nodes"]) * 0.1
    
    # Calculate ML-based risk score
    ml_risk = base_risk + anomaly_factor + connection_factor
    
    return min(ml_risk, 10.0)  # Cap at reasonable value

def generate_case_report(case_id, use_enhanced_risk=False, use_ml_analysis=False):
    linked_entities = []

    for edge in graph["edges"]:
        if edge["from"] == case_id:
            entity_id = edge["to"]
            entity_type = graph["nodes"][entity_id]["type"]

            if use_ml_analysis:
                risk_score = get_ml_based_risk_score(entity_id)
            elif use_enhanced_risk:
                risk_score = get_enhanced_risk_score(entity_id)
            else:
                risk_score = get_risk_score(entity_id)

            # Include anomaly score if available
            anomaly_score = graph["nodes"][entity_id].get("anomaly_score", 0.0)
            
            linked_entities.append({
                "entity": entity_id,
                "type": entity_type,
                "risk_score": risk_score,
                "anomaly_score": anomaly_score,
                "relation": edge["relation"],
                "cluster_id": graph["nodes"][entity_id].get("cluster_id", "unclustered")
            })

    # Adjust priority calculation based on analysis type
    if use_ml_analysis:
        priority = "HIGH" if any(
            e["risk_score"] > 2.0 for e in linked_entities
        ) else ("MEDIUM" if any(
            e["risk_score"] > 1.0 for e in linked_entities
        ) else "LOW")
    elif use_enhanced_risk:
        priority = "HIGH" if any(
            e["risk_score"] > 1.5 for e in linked_entities
        ) else "MEDIUM"
    else:
        priority = "HIGH" if any(
            e["risk_score"] > 1 for e in linked_entities
        ) else "MEDIUM"

    return {
        "case_id": case_id,
        "total_entities": len(linked_entities),
        "priority": priority,
        "linked_entities": linked_entities,
        "risk_model": "ml_analysis" if use_ml_analysis else ("enhanced" if use_enhanced_risk else "standard"),
        "anomaly_detection_applied": use_ml_analysis
    }


def get_visualization_data(include_analytics=False):
    """
    Generate visualization-friendly data for plotting the intelligence graph
    """
    nodes_for_viz = []
    edges_for_viz = []

    # Convert nodes to visualization format
    for node_id, node_data in graph["nodes"].items():
        node_info = {
            "id": node_id,
            "label": node_id,
            "type": node_data["type"],
            "size": max(10, node_data["count"] * 5),  # Size based on count
            "color": get_node_color(node_data["type"]),
            "title": f"{node_id}<br>Type: {node_data['type']}<br>Count: {node_data['count']}<br>First seen: {time.ctime(node_data['first_seen'])}<br>Last seen: {time.ctime(node_data['last_seen'])}",
            "connected_nodes_count": len(node_data["connected_nodes"])
        }
        
        # Include additional analytics if requested
        if include_analytics:
            node_info.update({
                "risk_score": node_data.get("risk_score", 0),
                "anomaly_score": node_data.get("anomaly_score", 0),
                "cluster_id": node_data.get("cluster_id", "unclustered")
            })
        
        nodes_for_viz.append(node_info)

    # Convert edges to visualization format
    for edge in graph["edges"]:
        edge_info = {
            "from": edge["from"],
            "to": edge["to"],
            "label": edge["relation"],
            "title": f"{edge['relation']}<br>{time.ctime(edge['timestamp'])}"
        }
        
        # Include edge strength if analytics requested
        if include_analytics:
            edge_info["strength"] = edge.get("strength", 1.0)
        
        edges_for_viz.append(edge_info)

    result = {
        "nodes": nodes_for_viz,
        "edges": edges_for_viz
    }
    
    # Include additional analytics if requested
    if include_analytics:
        result.update({
            "clustering_info": graph["clusters"],
            "temporal_patterns": graph["temporal_data"],
            "ml_model_stats": graph["ml_models"]
        })
    
    return result


def get_node_color(node_type):
    """
    Return color based on node type for visualization
    """
    colors = {
        "case": "#FF6B6B",      # Red for cases
        "upi": "#4ECDC4",       # Teal for UPI IDs
        "phone": "#45B7D1",     # Blue for phones
        "url": "#96CEB4",       # Green for URLs
        "behavior": "#FFEAA7",  # Yellow for behaviors
        "default": "#DDA0DD"    # Purple for others
    }
    return colors.get(node_type, colors["default"])


# Load dataset insights at module level
try:
    from .dataset_integration import initialize_dataset_enhancement
    from .transcript_analysis import initialize_transcript_enhancement
    
    # Initialize dataset enhancement
    DATASET_ANALYSIS, RISK_INDICATORS = initialize_dataset_enhancement()

    # Initialize transcript enhancement
    TRANSCRIPT_ENHANCEMENT_DATA = initialize_transcript_enhancement()
except ImportError:
    # Fallback for when running as standalone script
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from intelligence_graph.dataset_integration import initialize_dataset_enhancement
    from intelligence_graph.transcript_analysis import initialize_transcript_enhancement
    
    # Initialize dataset enhancement
    DATASET_ANALYSIS, RISK_INDICATORS = initialize_dataset_enhancement()

    # Initialize transcript enhancement
    TRANSCRIPT_ENHANCEMENT_DATA = initialize_transcript_enhancement()


def get_statistics():
    """
    Get statistics about the intelligence graph
    """
    stats = {
        "total_nodes": len(graph["nodes"]),
        "total_edges": len(graph["edges"]),
        "node_types": {},
        "high_risk_entities": [],
        "anomaly_entities": [],
        "cluster_stats": {},
        "temporal_stats": {},
        "ml_model_stats": {},
        "dataset_insights": DATASET_ANALYSIS,
        "risk_indicators": RISK_INDICATORS,
        "transcript_insights": TRANSCRIPT_ENHANCEMENT_DATA,
        "feedback_stats": get_feedback_statistics()
    }

    # Count node types
    for node_id, node_data in graph["nodes"].items():
        node_type = node_data["type"]
        if node_type not in stats["node_types"]:
            stats["node_types"][node_type] = 0
        stats["node_types"][node_type] += 1

        # Track high-risk entities (those with count > 1)
        if node_data["count"] > 1:
            stats["high_risk_entities"].append({
                "id": node_id,
                "type": node_type,
                "count": node_data["count"],
                "connected_nodes": len(node_data["connected_nodes"]),
                "anomaly_score": node_data.get("anomaly_score", 0)
            })

        # Track anomalous entities
        if node_data.get("anomaly_score", 0) > 0.5:  # Above threshold
            stats["anomaly_entities"].append({
                "id": node_id,
                "type": node_type,
                "anomaly_score": node_data.get("anomaly_score", 0),
                "count": node_data["count"]
            })

    # Sort high-risk entities by count
    stats["high_risk_entities"].sort(key=lambda x: x["count"], reverse=True)
    stats["anomaly_entities"].sort(key=lambda x: x["anomaly_score"], reverse=True)

    # Add clustering statistics
    stats["cluster_stats"] = {
        "total_clusters": len(graph["clusters"]),
        "largest_cluster_size": max([len(nodes) for nodes in graph["clusters"].values()], default=0),
        "average_cluster_size": sum(len(nodes) for nodes in graph["clusters"].values()) / len(graph["clusters"]) if graph["clusters"] else 0
    }

    # Add temporal statistics
    stats["temporal_stats"] = {
        "hourly_patterns": dict(graph["temporal_data"].get("hourly_patterns", {})),
        "daily_patterns": dict(graph["temporal_data"].get("daily_patterns", {}))
    }

    # Add ML model statistics
    stats["ml_model_stats"] = dict(graph["ml_models"])

    return stats


def get_feedback_statistics():
    """
    Get statistics about feedback and learning
    """
    if not graph["feedback_log"]:
        return {
            "total_feedback": 0,
            "positive_feedback": 0,
            "negative_feedback": 0,
            "accuracy_improvement": 0.0
        }
    
    total = len(graph["feedback_log"])
    positive = sum(1 for f in graph["feedback_log"] if f.get("correct_prediction", False))
    negative = total - positive
    
    return {
        "total_feedback": total,
        "positive_feedback": positive,
        "negative_feedback": negative,
        "accuracy": positive / total if total > 0 else 0.0
    }


def log_feedback(prediction_id, actual_outcome, predicted_outcome, feedback_note=""):
    """
    Log feedback to improve ML models
    """
    feedback_entry = {
        "prediction_id": prediction_id,
        "actual_outcome": actual_outcome,
        "predicted_outcome": predicted_outcome,
        "feedback_note": feedback_note,
        "timestamp": time.time(),
        "correct_prediction": actual_outcome == predicted_outcome
    }
    
    graph["feedback_log"].append(feedback_entry)
    
    # Keep only recent feedback (last 1000 entries)
    if len(graph["feedback_log"]) > 1000:
        graph["feedback_log"] = graph["feedback_log"][-1000:]


def get_enhanced_risk_score(node_id, base_score=None):
    """
    Get risk score enhanced with dataset insights
    """
    if node_id in graph["nodes"]:
        base_count = graph["nodes"][node_id]["count"]

        # Apply risk multipliers based on dataset analysis
        fraud_mult = RISK_INDICATORS.get('fraud_multiplier', 1.0)
        urgency_mult = RISK_INDICATORS.get('urgency_multiplier', 1.0)
        info_theft_mult = RISK_INDICATORS.get('info_theft_multiplier', 1.0)

        # Determine multiplier based on node type
        node_type = graph["nodes"][node_id]["type"]
        if node_type == "upi":
            multiplier = fraud_mult
        elif node_type == "url":
            multiplier = info_theft_mult
        elif node_type == "phone":
            multiplier = urgency_mult
        else:
            multiplier = (fraud_mult + urgency_mult + info_theft_mult) / 3

        enhanced_score = base_count * multiplier
        return min(enhanced_score, 10.0)  # Cap at reasonable value

    return 0


def get_regionally_adapted_threshold():
    """
    Get scam detection threshold adapted based on regional fraud statistics
    """
    fraud_percentage = DATASET_ANALYSIS.get('crime_percentages', {}).get('Fraud', 0)

    # Lower threshold in high-fraud regions (more sensitive detection)
    if fraud_percentage > 40:
        return 0.25  # Lower threshold for high-risk areas
    elif fraud_percentage > 25:
        return 0.30
    else:
        return 0.35  # Default threshold


def get_anomaly_score(node_id):
    """
    Get the anomaly score for a specific node
    """
    if node_id in graph["nodes"]:
        return graph["nodes"][node_id].get("anomaly_score", 0.0)
    return 0.0


def get_cluster_info(node_id):
    """
    Get cluster information for a specific node
    """
    if node_id in graph["nodes"]:
        cluster_id = graph["nodes"][node_id].get("cluster_id", "unclustered")
        cluster_members = graph["clusters"].get(cluster_id, [])
        return {
            "cluster_id": cluster_id,
            "cluster_size": len(cluster_members),
            "cluster_members": cluster_members
        }
    return {"cluster_id": "unclustered", "cluster_size": 0, "cluster_members": []}


def get_temporal_pattern(hour=None, day_of_week=None):
    """
    Get temporal patterns for specific time periods
    """
    patterns = {}
    if hour is not None:
        patterns["hourly"] = graph["temporal_data"]["hourly_patterns"].get(hour, 0)
    if day_of_week is not None:
        patterns["daily"] = graph["temporal_data"]["daily_patterns"].get(day_of_week, 0)
    
    return patterns


def get_ml_classification(node_id):
    """
    Get ML-based classification for a node
    """
    if node_id not in graph["nodes"]:
        return "unknown"
    
    node_data = graph["nodes"][node_id]
    
    # Simple classification based on features
    if node_data["type"] == "case":
        # Classify based on connected entities
        connected_types = [graph["nodes"][conn]["type"] for conn in node_data["connected_nodes"]]
        if "upi" in connected_types and "url" in connected_types:
            return "financial_scam"
        elif "phone" in connected_types and "behavior" in connected_types:
            return "social_engineering"
        else:
            return "potential_scam"
    elif node_data["type"] in ["upi", "phone", "url"]:
        # High count and high anomaly score indicate malicious
        if node_data["count"] > 5 and node_data.get("anomaly_score", 0) > 0.6:
            return "malicious_entity"
        elif node_data["count"] > 2:
            return "suspicious_entity"
        else:
            return "benign_entity"
    else:
        return "unknown"


if __name__ == "__main__":

    test_case_1 = {
        "case_id": "SCAM_001",
        "entities": {
            "upi": ["fraud@ybl"],
            "phone": ["+919876543210"],
            "url": ["fake-kyc.in"]
        },
        "behavioral_tags": ["urgency", "authority"],
        "categories": ["bank_fraud", "identity_theft"],
        "timestamp": time.time()
    }

    test_case_2 = {
        "case_id": "SCAM_002",
        "entities": {
            "upi": ["fraud@ybl"],          # reused UPI
            "phone": ["+919876543210"],    # reused phone
            "url": ["fake-kyc.in"]         # reused URL
        },
        "behavioral_tags": ["urgency"],
        "categories": ["bank_fraud"],
        "timestamp": time.time()
    }

    process_case(test_case_1)
    process_case(test_case_2)

    print("\nCASE REPORT (LATEST CASE):")
    report = generate_case_report("SCAM_002", use_ml_analysis=True)
    print(report)
    
    print("\nVISUALIZATION DATA (with analytics):")
    viz_data = get_visualization_data(include_analytics=True)
    print(f"Nodes: {len(viz_data['nodes'])}, Edges: {len(viz_data['edges'])}")
    
    print("\nSTATISTICS:")
    stats = get_statistics()
    print(f"Total nodes: {stats['total_nodes']}, Total edges: {stats['total_edges']}")
    print(f"Clusters: {stats['cluster_stats']['total_clusters']}")
    print(f"Anomalies detected: {len(stats['anomaly_entities'])}")
    
    # Test feedback logging
    log_feedback("pred_001", "malicious", "malicious", "Correctly identified scam")
    log_feedback("pred_002", "benign", "malicious", "False positive")
    
    print(f"Feedback stats: {get_feedback_statistics()}")
