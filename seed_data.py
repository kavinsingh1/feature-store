import numpy as np
from aerospike_helpers1 import client_connect, pack_embedding, NAMESPACE, USER_SET, ITEM_SET, SESSION_SET, RECO_SET

client = client_connect()

# Seed 5 users
for uid in range(1, 60):
    key = (NAMESPACE, USER_SET, f"user{uid}")
    bins = {
        "user_id": f"user{uid}",
        "stats": {"lifetime_purchases": np.random.randint(1, 20),
                  "avg_order_value": float(np.random.uniform(10, 100))},
        "embed": pack_embedding(np.random.rand(10).astype(np.float32))
    }
    client.put(key, bins)

# Seed 5 items
for iid in range(1, 60):
    key = (NAMESPACE, ITEM_SET, f"item{iid}")
    bins = {
        "item_id": f"item{iid}",
        "embed": pack_embedding(np.random.rand(10).astype(np.float32))
    }
    client.put(key, bins)

# seed_data.py (add below user/item seeding)
#from aerospike_helpers import SESSION_SET, RECO_SET, NAMESPACE

# Seed sessions
for sid in range(1, 60):
    key = (NAMESPACE, SESSION_SET, f"session{sid}")
    bins = {
        "session_id": f"session{sid}",
        "user_id": f"user{sid}",
        "clicks": {f"item{i}": int(np.random.randint(1, 5)) for i in range(1, 4)},
        "cart_items": [f"item{i}" for i in np.random.choice(range(1, 6), 2, replace=False)],
        "last_event_ts": int(np.random.randint(1_700_000_000, 1_800_000_000)),
    }
    client.put(key, bins, meta={"ttl": 1800})  # 30min TTL


for uid in range(1, 60):
    key = (NAMESPACE, RECO_SET, f"user{uid}")
    recs = [
        {"item_id": f"item{i}", "score": float(np.random.rand())}
        for i in np.random.choice(range(1, 6), 3, replace=False)
    ]
    bins = {
        "user_id": f"user{uid}",
        "topN": recs,
        "generated_ts": int(np.random.randint(1_700_000_000, 1_800_000_000)),
    }
    client.put(key, bins, meta={"ttl": 3600})  # 1h TTL


print("Dummy users and items seeded.")

