"""
Downloads financial fraud dataset for training.
"""

import os
import urllib.request

DATA_DIR = os.path.join(os.path.dirname(__file__), "raw")
os.makedirs(DATA_DIR, exist_ok=True)

DATASET_URL = "https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv"
OUTPUT_PATH = os.path.join(DATA_DIR, "transactions.csv")


def download():
    if os.path.exists(OUTPUT_PATH):
        print("✅ Dataset already exists, skipping download.")
        return

    print("⬇️ Downloading fraud dataset...")
    urllib.request.urlretrieve(DATASET_URL, OUTPUT_PATH)
    print(f"✅ Saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    download()