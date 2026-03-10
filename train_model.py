import pandas as pd
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

data = pd.read_csv("dataset.csv")

le_role = LabelEncoder()
data["role"] = le_role.fit_transform(data["role"])

X = data[["skill_level", "internships", "projects"]]
y = data["role"]

model = RandomForestClassifier(n_estimators=200)
model.fit(X, y)

with open("model.pkl", "wb") as f:
    pickle.dump((model, le_role), f)

print("Model trained successfully!")