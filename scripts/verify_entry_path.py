import json
import os
import networkx as nx

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES_PATH = os.path.join(BASE_DIR, "src", "data", "nodes.json")
ROOMS_PATH = os.path.join(BASE_DIR, "src", "data", "rooms.json")
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")

def verify_paths():
    print("Loading Graph Data...")
    
    # Nodes
    with open(NODES_PATH, 'r') as f:
        nodes = json.load(f)['nodes']
    with open(ROOMS_PATH, 'r') as f:
        rooms = json.load(f)['rooms']
        
    G = nx.Graph()
    
    node_ids = set()
    for n in nodes + rooms:
        G.add_node(n['id'], name=n['name'])
        node_ids.add(n['id'])
        
    # Edges
    with open(EDGES_PATH, 'r') as f:
        edges = json.load(f)['edges']
        
    for e in edges:
        if e['from'] in node_ids and e['to'] in node_ids:
            G.add_edge(e['from'], e['to'], weight=e['weight'])
            
    print(f"Graph Built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges.")
    
    # Check Connectivity from Main Entrance
    start_node = "node-g-ent-main"
    if start_node not in G:
        print(f"[CRITICAL] Main Entrance '{start_node}' is MISSING from graph!")
        return
        
    # Check accessibility to a few random targets
    targets = ["lab-129", "office-011", "room-101"]
    
    for t in targets:
        if t in G:
            try:
                path = nx.shortest_path(G, start_node, t)
                print(f"[PASS] Path to {t}: Found ({len(path)} steps)")
            except nx.NetworkXNoPath:
                print(f"[FAIL] Path to {t}: NO PATH FOUND")
                # Diagnose neighbors
                print(f"  Start Node Neighbors: {list(G.neighbors(start_node))}")
        else:
             print(f"[SKIP] Target {t} not in graph")

    # Overall reachable count
    reachable = nx.single_source_shortest_path_length(G, start_node)
    print(f"Total reachable nodes from Entrance: {len(reachable)} / {G.number_of_nodes()}")
    
    if len(reachable) < G.number_of_nodes() * 0.5:
        print("[CRITICAL] Less than 50% of the graph is reachable. Major disconnection detected.")

if __name__ == "__main__":
    verify_paths()
