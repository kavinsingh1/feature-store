from fastapi import FastAPI
from serve_predict import predict_score
from serve_predict import get_session_features, get_recommendations
from fastapi.responses import JSONResponse
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://127.0.0.1:5500"] if using VSCode Live Server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve index.html at "/"
@app.get("/")
async def root():
    return FileResponse("index.html")

@app.get("/predict")
def predict(user_id: str, item_id: str):
    score = predict_score(user_id, item_id)
    return {"user_id": user_id, "item_id": item_id, "score": score}


@app.get("/session")
def session(session_id: str):
    return get_session_features(session_id)

@app.get("/recommendations")
def recommendations(user_id: str):
    return {"user_id": user_id, "recs": get_recommendations(user_id)}


# Example Python function
def add_numbers(a: int, b: int) -> int:
    return a + b

@app.get("/add")
async def add(x: int, y: int):
    result = add_numbers(x, y)
    return JSONResponse(content={"result": result})

