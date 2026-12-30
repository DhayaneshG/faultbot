import json
import random

with open("data/pages.jsonl", encoding="utf-8") as f:
    records = [json.loads(line) for line in f]

for r in random.sample(records, 10):
    print(f"\n=== {r['source']}, page {r['page']} ===")
    print(r["text"][:400])