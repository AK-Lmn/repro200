import argparse
import json
import random

def get_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()

def morris_counter(n):
    c = 0
    for _ in range(n):
        if random.random() < (1.0 / (2 ** c)):
            c += 1
    return (2 ** c) - 1

def main():
    args = get_args()
    random.seed(args.seed)
    
    N = 1000
    trials = 1000
    
    total_estimate = 0
    for _ in range(trials):
        total_estimate += morris_counter(N)
        
    avg_estimate = total_estimate / trials
    
    result = avg_estimate / N
    
    print(json.dumps({"value": result}))

if __name__ == "__main__":
    main()
