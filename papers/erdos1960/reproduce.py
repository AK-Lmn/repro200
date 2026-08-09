import argparse
import json
import random
from collections import deque

def get_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()

def giant_component_size(n, p):
    # Generate random graph
    adj = {i: [] for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            if random.random() < p:
                adj[i].append(j)
                adj[j].append(i)
                
    # Find largest component
    visited = set()
    max_comp = 0
    
    for i in range(n):
        if i not in visited:
            # BFS
            comp_size = 0
            q = deque([i])
            visited.add(i)
            
            while q:
                curr = q.popleft()
                comp_size += 1
                for neighbor in adj[curr]:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        q.append(neighbor)
                        
            if comp_size > max_comp:
                max_comp = comp_size
                
    return max_comp

def main():
    args = get_args()
    random.seed(args.seed)
    
    N = 2000
    c = 2.0
    p = c / (N - 1)
    trials = 30
    
    total_max_comp = 0
    for _ in range(trials):
        total_max_comp += giant_component_size(N, p)
        
    avg_max_comp = total_max_comp / trials
    
    result = avg_max_comp / N
    
    print(json.dumps({"value": result}))

if __name__ == "__main__":
    main()
