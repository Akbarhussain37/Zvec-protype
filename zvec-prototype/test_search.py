import json
from search import ZvecSearchEngine

print("\n--- 1. Inspecting Structure of data.json ---")
with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)
    print(json.dumps(data[:3], indent=2))

print("\n--- 2 & 3. Verifying embedded fields and printing 5 samples ---")
engine = ZvecSearchEngine()
for i in range(5):
    print(f"Doc {i}: {engine.metadata[i]['document']}")
    
print("\n--- 4, 5 & 6. Search for 'What is leave policy?' and check similarities ---")
results = engine.search("What is leave policy?", top_k=5)
print("\nTop 5 retrieved documents for 'What is leave policy?':")
for i in range(len(results['ids'])):
    print(f"\nMatch {i+1} (Distance: {results['distances'][i]:.2f}):")
    print(results['documents'][i])
