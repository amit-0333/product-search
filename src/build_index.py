import sys
import faiss
import pandas as pd
from sentence_transformers import SentenceTransformer

root = sys.argv[1]
cat = pd.read_parquet(f"{root}/catalogue.parquet")
model = SentenceTransformer(f"{root}/more_data")
emb = model.encode(cat.text.tolist(), batch_size=256, normalize_embeddings=True,
                   show_progress_bar=True).astype("float32")
index = faiss.IndexFlatIP(emb.shape[1])
index.add(emb)
faiss.write_index(index, f"{root}/index.faiss")
print("indexed:", index.ntotal)
