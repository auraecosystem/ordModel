from sentence_transformers import CrossEncoder
import numpy as np

model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L12-v2")

pairs = [[query, chunk] for chunk in retrieved_chunks]
scores = model.predict(pairs)
scores = np.asarray(scores)

ranked_indices = scores.argsort()[::-1][:retrieve_num_of_documents]
reranked_chunks = [retrieved_chunks[i] for i in ranked_indices]
