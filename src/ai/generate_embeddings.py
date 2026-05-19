import ollama
import pandas as pd

df = pd.read_csv("data/bronze/people.csv")
df["embedding"] = df["name"].apply(
    lambda x: ollama.embeddings(model="nomic-embed-text", prompt=x)["embedding"]
)
df.to_json("data/silver/people_with_embeddings.json", orient="records")
print(df.head())