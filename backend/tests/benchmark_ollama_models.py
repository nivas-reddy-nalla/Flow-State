#!/usr/bin/env python3
"""
Benchmark all available Ollama models for categorization speed

Finds the fastest model for fallback when BitNet.cpp unavailable
"""

import time
import requests
import json
import sys
from typing import List, Dict, Any

OLLAMA_BASE_URL = "http://localhost:11434"

# Models detected from the system
MODELS = [
    "deepseek-r1:8b",
    "llava:7b", 
    "gemma3:12b",
    "gpt-oss:20b",
    "gemma3:27b"
]

TEST_PROMPTS = [
    "Categorize in one word: writing Python code in VSCode",
    "Categorize in one word: reading research paper on machine learning",
    "Categorize in one word: watching YouTube tutorial video",
    "Categorize in one word: debugging JavaScript application",
    "Categorize in one word: participating in team meeting on Zoom"
]

def check_ollama_running() -> bool:
    """Check if Ollama service is running"""
    try:
        response = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        return response.status_code == 200
    except:
        return False

def benchmark_model(model: str, iterations: int = 5) -> Dict[str, Any]:
    """Benchmark a single model"""
    times = []
    responses = []
    
    print(f"\n  Testing {model}...")
    
    for i in range(iterations):
        prompt = TEST_PROMPTS[i % len(TEST_PROMPTS)]
        start = time.time()
        
        try:
            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 20
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                elapsed = time.time() - start
                times.append(elapsed)
                result = response.json()
                responses.append(result.get('response', '').strip())
                print(f"    Iteration {i+1}: {elapsed:.3f}s - {responses[-1][:50]}")
            else:
                print(f"    Iteration {i+1}: Failed (status {response.status_code})")
                
        except Exception as e:
            print(f"    Iteration {i+1}: Error - {str(e)}")
    
    if not times:
        return None
    
    avg_time = sum(times) / len(times)
    return {
        'model': model,
        'avg_time': avg_time,
        'min_time': min(times),
        'max_time': max(times),
        'std_dev': (sum((t - avg_time) ** 2 for t in times) / len(times)) ** 0.5,
        'sample_responses': responses[:3]
    }

def main():
    print("=" * 80)
    print("FlowState Ollama Model Benchmark")
    print("=" * 80)
    
    # Check Ollama is running
    if not check_ollama_running():
        print("\n❌ Error: Ollama service is not running!")
        print("   Start it with: ollama serve")
        sys.exit(1)
    
    print("\n✅ Ollama service is running")
    print(f"\nBenchmarking {len(MODELS)} models with {len(TEST_PROMPTS)} categorization tasks...")
    print("This will take a few minutes...")
    
    results = []
    for model in MODELS:
        print(f"\n{'─' * 80}")
        print(f"Testing: {model}")
        print(f"{'─' * 80}")
        
        result = benchmark_model(model)
        if result:
            results.append(result)
            print(f"\n  ✓ Average: {result['avg_time']:.3f}s")
            print(f"  ✓ Range: {result['min_time']:.3f}s - {result['max_time']:.3f}s")
            print(f"  ✓ Std Dev: {result['std_dev']:.3f}s")
        else:
            print(f"\n  ✗ Failed to benchmark {model}")
    
    # Sort by speed
    results.sort(key=lambda x: x['avg_time'])
    
    print("\n" + "=" * 80)
    print("BENCHMARK RESULTS (fastest to slowest)")
    print("=" * 80)
    
    for i, result in enumerate(results, 1):
        speedup = results[-1]['avg_time'] / result['avg_time'] if i == 1 else results[0]['avg_time'] / result['avg_time']
        print(f"\n{i}. {result['model']}")
        print(f"   Average: {result['avg_time']:.3f}s")
        print(f"   Range:   {result['min_time']:.3f}s - {result['max_time']:.3f}s")
        print(f"   Speedup: {speedup:.2f}x {'🏆' if i == 1 else ''}")
    
    if results:
        print("\n" + "=" * 80)
        print(f"🏆 WINNER: {results[0]['model']}")
        print(f"   {results[0]['avg_time']:.3f}s average categorization time")
        print(f"   {(results[-1]['avg_time'] / results[0]['avg_time']):.2f}x faster than slowest")
        print("=" * 80)
        
        # Save results
        output_file = '/Users/nivasreddy.n/Desktop/FlowState/backend/tests/ollama_benchmark_results.json'
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n📊 Results saved to: {output_file}")
        
        # Generate config recommendation
        print("\n" + "=" * 80)
        print("CONFIGURATION RECOMMENDATION")
        print("=" * 80)
        print(f"\nUpdate backend/config.yaml with:")
        print(f"""
processor:
  bitnet_fallback:
    model: "{results[0]['model']}"  # Fastest model ({results[0]['avg_time']:.3f}s)
    temperature: 0.1

ollama:
  models:
    fast: "{results[0]['model']}"  # For quick categorization
    deep: "{results[-1]['model']}"  # For comprehensive analysis
""")
    else:
        print("\n❌ No successful benchmarks")

if __name__ == "__main__":
    main()

