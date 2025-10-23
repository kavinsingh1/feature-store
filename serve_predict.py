# serve_predict.py
import joblib
import numpy as np
from aerospike_helpers1 import client_connect, unpack_embedding
from aerospike_helpers1 import SESSION_SET, RECO_SET, USER_SET, NAMESPACE, ITEM_SET
import aerospike

#AERO_CONFIG = {
#    'hosts': [('127.0.0.1', 3000)],
#    # add policy options as needed
#}

#aero = aerospike.client(AERO_CONFIG).connect()

#NAMESPACE = 'test'
#USER_SET = 'users'
#ITEM_SET = 'items'
#SESSION_SET = "session"
#RECO_SET = "recommendations"


MODEL_PATH = 'model.joblib'  # trained model (sklearn/LightGBM etc.)
EMBED_DIM = 64

model = joblib.load(MODEL_PATH)
aero = client_connect()

def get_user_item_features(user_id: str, item_id: str):

    keys = [
     (NAMESPACE, USER_SET, user_id),
    (NAMESPACE, ITEM_SET, item_id)
    ]

    # batch get
    #records = aero.get_many([user_key, item_key])
    records = aero.batch_read(keys)


    # records is list of (key, metadata, bins)
    user_bins = records.batch_records[0].record[2] or {}
    item_bins = records.batch_records[1].record[2] or {}

    # extract numeric features
    features = []
    # example: lifetime_purchases
    lifetime = user_bins.get('stats', {}).get('lifetime_purchases', 0)
    features.append(lifetime)
    avg_order = user_bins.get('stats', {}).get('avg_order_value', 0.0)
    features.append(avg_order)

    # include user embedding
    if 'embed' in user_bins:
        u_emb = unpack_embedding(user_bins['embed'], EMBED_DIM)
    else:
        u_emb = np.zeros(EMBED_DIM, dtype=np.float32)
    # include item embedding
    if 'embed' in item_bins:
        i_emb = unpack_embedding(item_bins['embed'], EMBED_DIM)
    else:
        i_emb = np.zeros(EMBED_DIM, dtype=np.float32)

    # simple feature vector: numeric + concat embeddings
    numeric = np.array(features, dtype=np.float32)
    #fv = np.concatenate([numeric, u_emb, i_emb])
    fv = np.concatenate([ u_emb, i_emb])    # concatenate only user and item embedding features.
    return fv

def predict_score(user_id, item_id):
    fv = get_user_item_features(user_id, item_id)
    # model expects 2D
    score = model.predict_proba(fv.reshape(1, -1))[:, 1]  # if classification
    return float(score[0])


def get_session_features(session_id: str):
    key = (NAMESPACE, SESSION_SET, session_id)
    _, _, bins = aero.get(key)
    return bins or {}

def get_recommendations(user_id: str):
    key = (NAMESPACE, RECO_SET, user_id)
    _, _, bins = aero.get(key)
    return bins.get("topN", []) if bins else []


xx = predict_score("user1","item1")
#print(xx)
