import numpy as np
from sklearn.linear_model import LogisticRegression
import joblib

# create dummy training data
# np.random.rand(500, 20) generates a 500×20 array of random numbers between 0 and 1.
#500 → number of samples
#20 → number of features
X = np.random.rand(500, 20)

#Since X is generated with np.random.rand(500, 20), each element is in [0,1).
#The sum of first two columns is in [0,2).
#So (X[:,0] + X[:,1] > 1) will give roughly half 0s and half 1s.
#This is perfect for logistic regression because the target y now contains two classes.

y = (X[:, 0] + X[:, 1] > 1).astype(int)

model = LogisticRegression()

model.fit(X, y)

joblib.dump(model, "model.joblib")
print("Dummy model trained and saved to model.joblib")

#=========== ***** CHECK DATA ****** =============


# 3. Extract human-readable info
model_info = {
    "params": model.get_params(),                 # hyperparameters
    "classes": model.classes_.tolist(),           # class labels
    "coef": model.coef_.tolist(),                 # learned weights
    "intercept": model.intercept_.tolist()        # bias
}

#import json
#with open("model_params.json", "w") as f:
#    json.dump(model_info, f, indent=2)


