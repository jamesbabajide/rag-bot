# import os
# os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# from transformers import AutoTokenizer, AutoModel
# import numpy as np
# import faiss
# from pypdf import PdfReader
# # from google import genai
# import google.generativeai as genai
# from django.conf import settings


# # Configure Gemini
# # api_key = os.getenv("GEMINI_API_KEY")

# genai.configure(api_key=settings.GEMINI_API_KEY)

# # Load BERT tokenizer + model
# tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased")
# model     = AutoModel.from_pretrained("bert-base-uncased")
# dim       = model.config.hidden_size

# # FAISS index and in-memory store
# index     = faiss.IndexFlatL2(dim)
# documents = []      # List of text chunks

# def chunk_text(text, size=1000, overlap=200):
#     chunks = []
#     start = 0
#     while start < len(text):
#         end = min(start + size, len(text))
#         chunks.append(text[start:end])
#         start += size - overlap
#     return chunks

# def ingest_pdf(path):
#     """Parse PDF, chunk text, embed chunks, add to FAISS index."""
#     reader = PdfReader(path)
#     for page in reader.pages:
#         text = page.extract_text() or ""
#         for chunk in chunk_text(text):
#             inputs  = tokenizer(chunk, return_tensors="pt", truncation=True, max_length=512)
#             outputs = model(**inputs)
#             emb     = outputs.last_hidden_state.mean(dim=1).detach().numpy().astype(np.float32)
#             index.add(emb)
#             documents.append(chunk)

# def get_rag_answer(query, top_k=2):
#     """Embed query, retrieve top_k chunks, and ask Gemini for an answer."""
#     # 1. Embed query
#     inputs  = tokenizer(query, return_tensors="pt", truncation=True, max_length=512)
#     outputs = model(**inputs)
#     q_emb   = outputs.last_hidden_state.mean(dim=1).detach().numpy().astype(np.float32)

#     # 2. Retrieve nearest chunks
#     _, indices = index.search(q_emb, k=top_k)
#     # context    = "\n\n".join(documents[i] for i in indices[0])
#     context = "\n\n".join(doc.page_content for doc in documents)

#     # context = "\n\n".join(documents[i].page_content for i in indices[0] if i < len(documents))


#     # 3. Query Gemini
#     chat_model = genai.GenerativeModel("gemini-1.0-pro-latest")
#     chat       = chat_model.start_chat()
#     prompt     = f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"
#     response   = chat.send_message(prompt)
#     return response.text.strip()
