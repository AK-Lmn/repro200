import argparse
import json
import math
import random

def get_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()

def quicksort_hoare(arr):
    comparisons = [0]
    
    def _quicksort(a, low, high):
        if low < high:
            pi = partition(a, low, high)
            _quicksort(a, low, pi)
            _quicksort(a, pi + 1, high)

    def partition(a, low, high):
        pivot = a[low + (high - low) // 2]
        i = low - 1
        j = high + 1
        while True:
            i += 1
            comparisons[0] += 1
            while a[i] < pivot:
                i += 1
                comparisons[0] += 1
                
            j -= 1
            comparisons[0] += 1
            while a[j] > pivot:
                j -= 1
                comparisons[0] += 1
                
            if i >= j:
                return j
            a[i], a[j] = a[j], a[i]

    _quicksort(arr, 0, len(arr) - 1)
    return comparisons[0]

def main():
    args = get_args()
    random.seed(args.seed)
    
    N = 10000
    trials = 100
    
    total_comparisons = 0
    for _ in range(trials):
        arr = list(range(N))
        random.shuffle(arr)
        total_comparisons += quicksort_hoare(arr)
        
    avg_comparisons = total_comparisons / trials
    expected = 2 * N * math.log(N)
    
    result = avg_comparisons / expected
    
    print(json.dumps({"value": result}))

if __name__ == "__main__":
    main()
