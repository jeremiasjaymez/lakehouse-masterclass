from dagster import asset
import ollama
import pandas as pd
from pathlib import Path

REPO_ROOT = Path(__file__).parents[4]


@asset(deps=["bronze_people"])
def silver_people_embeddings():
    df = pd.read_csv(REPO_ROOT / "data" / "bronze" / "people.csv")
    df["embedding"] = df["name"].apply(
        lambda x: ollama.embeddings(model="nomic-embed-text", prompt=x)["embedding"]
    )
    return df