import aerospike
import hashlib

NAMESPACE   = "test"
BUCKET_SET  = "tiny_buckets"
BIN_NAME    = "records"

BUCKET_BITS = 9                    # same bits used during insert
BUCKET_MASK = (1 << BUCKET_BITS) - 1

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

def read_record(client, source_id: str, target_id: str):

    #if id are not passed
    if source_id is None or target_id is None:
        # skip malformed records
        return

    # Logical object key – you can change this if you want
    logical_key = f"{source_id}:{target_id}"

    # Decide which bucket it belongs to
    bucket_pk = bucket_for_logical_key(logical_key)
    bucket_key = (NAMESPACE, BUCKET_SET, bucket_pk)

    try:
        (key, meta, bins) = client.get (bucket_key)
    except aerospike.exception.RecordNotFound:
        print("Bucket does not exist")
        return None

    records_map = bins.get(BIN_NAME, {})

    # Map entry key is hash_id
#    if hash_id in records_map:
    print("FOUND entry in bucket:", bucket_pk)

    return records_map
  #  else:
   #     print("No matching logical record in bucket", bucket_pk)
    #    return None

def main():
    config = {"hosts": [("127.0.0.1", 3000)]}
    client = aerospike.client(config).connect()
    result = read_record(client, "2U68", "KE9K")
    print("Result:", result)



if __name__ == "__main__":
    main()