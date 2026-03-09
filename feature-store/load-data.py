import aerospike
import random
import string

# ---------------- CONFIG ----------------
NAMESPACE = "test"          # change if needed
SET_NAME = "tiny_set"      # change set name if you like

config = {
    "hosts": [("127.0.0.1", 3000)]   # change to your Aerospike node(s)
}

# ------------- HELPERS ------------------
def random_alnum(length: int) -> str:
    """Random alphanumeric string of given length."""
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def random_alpha(length: int) -> str:
    """Random alphabetic string of given length."""
    chars = string.ascii_uppercase
    return ''.join(random.choice(chars) for _ in range(length))

# ------------- MAIN LOGIC ---------------
def main():
    client = aerospike.client(config).connect()

    client.truncate(NAMESPACE, SET_NAME, 0)

    try:
        total = 10000000

        for i in range(total):
            # primary key for this record (you can choose your own scheme)
            pk = f"rec_{i:05d}"
            key = (NAMESPACE, SET_NAME, pk)

            bins = {
                "source_id": random_alnum(4),   # "XXXX" style alphanumeric
                "target_id": random_alnum(4),   # "XXXX" style alphanumeric
                "name":      random_alpha(8),   # "CCCCCCCC" style name
                "version":   random.randint(1, 10)
            }

            client.put(key, bins, {}, {"key": aerospike.POLICY_KEY_SEND})

            # Optional: show progress every 1000 records
            if (i + 1) % 1000 == 0:
                print(f"Inserted {i + 1} records")

        print("Done inserting 10,000 records.")

    finally:
        client.close()

if __name__ == "__main__":
    main()
