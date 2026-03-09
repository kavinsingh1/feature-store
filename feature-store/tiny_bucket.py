import aerospike
import hashlib
from aerospike_helpers.operations import map_operations, operations

# ---------- CONFIG ----------
NAMESPACE = "test"
SOURCE_SET = "tiny_set"       # original set with 10k records
BUCKET_SET = "tiny_buckets"    # new set with bucketized records
BIN_NAME = "records"           # Map bin

# Choose number of buckets (here 512 => 2^9)
BUCKET_BITS = 9
BUCKET_MASK = (1 << BUCKET_BITS) - 1   # 0x1FF

config = {
    "hosts": [("127.0.0.1", 3000)]
}


def bucket_for_logical_key(logical_key: str) -> str:
    """
    Hash logical key to a bucket primary key (as 8-char hex string).
    Using SHA-256 (available everywhere).
    """
    h = hashlib.sha256()
    h.update(logical_key.encode("utf-8"))
    digest_int = int.from_bytes(h.digest(), byteorder="big")

    bucket = digest_int & BUCKET_MASK
    return f"{bucket:08x}"   # e.g. '0000001f'


def migrate_record(client, key, bins):
    """
    Move one flat record into the appropriate bucket.
    """
    source_id = bins.get("source_id")
    target_id = bins.get("target_id")
    name = bins.get("name")
    version = bins.get("version")

    if source_id is None or target_id is None:
        # skip malformed records
        return

    # Logical object key – you can change this if you want
    logical_key = f"{source_id}:{target_id}"

    # Decide which bucket it belongs to
    bucket_pk = bucket_for_logical_key(logical_key)
    bucket_key = (NAMESPACE, BUCKET_SET, bucket_pk)

    # Value stored for this logical key
    value = {
        "source_id": source_id,
        "target_id": target_id,
        "name": name,
        "version": version
    }

    policy = {
        "key": aerospike.POLICY_KEY_SEND
    }

    # Put into Map bin using CDT operation
    ops = [
        operations.write("PK", bucket_pk),
        map_operations.map_put(BIN_NAME, logical_key, value)
    ]

    client.operate(bucket_key, ops, policy)

    # OPTIONAL: delete original record after successful migration
    # client.remove(key)


def main():
    client = aerospike.client(config).connect()

    client.truncate(NAMESPACE, BUCKET_SET, 0)

    try:
        # Scan original set
        scan = client.scan(NAMESPACE, SOURCE_SET)
        # For small volumes like 10k, results() is fine
        records = scan.results()

        print(f"Found {len(records)} records, migrating to bucket model...")

        for idx, (key, meta, bins) in enumerate(records, start=1):
            migrate_record(client, key, bins)

            if idx % 1000 == 0:
                print(f"Migrated {idx} records...")

        print("Migration finished.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
