FROM python:3.13-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir -r requirements.txt

COPY src src
COPY api api
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download('amit-033/product-search-files', local_dir='data')"
RUN python -c "from src.search import ProductSearch; ProductSearch('data')"

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
