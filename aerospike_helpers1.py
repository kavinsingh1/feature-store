# aerospike_helpers.py
import ast  # safer than eval
import aerospike
import numpy as np
import time
import struct
from fastapi.responses import JSONResponse

AERO_CONFIG = {
    'hosts': [('127.0.0.1', 3000)],
    # add policy options as needed
}

NAMESPACE = 'test'
USER_SET = 'webusers'
ITEM_SET = 'items'
SESSION_SET = "session"
RECO_SET = "recommendations"

def client_connect():
    client = aerospike.client(AERO_CONFIG).connect()
    return client

def pack_embedding(np_array: np.ndarray) -> bytes:
    # store float32 array as binary
    return np_array.astype(np.float32).tobytes()

def unpack_embedding(b: bytes, dim: int):
    arr = np.frombuffer(b, dtype=np.float32)
    if arr.shape[0] > 10:
        return np.frombuffer(b, dtype=np.float32).reshape((dim,))
    else:
        return np.frombuffer(b, dtype=np.float32).reshape((-1,))

def upsert_user_features(client, user_id: str, features: dict, ttl: int = 60*60*24*30):
    """
    features: map-like dict: {'profile': {...}, 'stats': {...}, 'embed': np.array([...])}
    """
    key = (NAMESPACE, USER_SET, user_id)
    bins = {}
    # place maps in bins
    if 'profile' in features:
        bins['profile'] = features['profile']
    if 'stats' in features:
        bins['stats'] = features['stats']
    if 'session' in features:
        bins['session'] = features['session']
    if 'embed' in features:
        bins['embed'] = pack_embedding(features['embed'])
    bins['ts'] = int(time.time()*1000)
    client.put(key, bins, meta={'ttl': ttl})



def get_recommendations(user_id: str):
    client = client_connect()
    key = (NAMESPACE, RECO_SET, user_id)

    try:
        _, _, bins = client.get(key)
        topn_raw = bins.get("topN", [])

        # If topN is a string, parse it into Python list
        if isinstance(topn_raw, str):
            try:
                topn = ast.literal_eval(topn_raw)  # safe conversion
            except:
                topn = []
        else:
            topn = topn_raw

        return JSONResponse(content={"user_id": user_id, "recommendations": topn})
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=404)
