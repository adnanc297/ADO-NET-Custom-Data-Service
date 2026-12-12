FROM python:3.11-slim
WORKDIR /workspace
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 libgl1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY train.py .
RUN mkdir -p /workspace/data /workspace/artifacts
CMD ["python","train.py","--epochs","20","--patience","4","--data-dir","/workspace/data","--output-dir","/workspace/artifacts"]
