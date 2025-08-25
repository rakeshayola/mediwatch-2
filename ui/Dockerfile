#copyright (c) 2025 Rakesh Ayolasomyajula. All rights reserved.
# Dockerfile for Mediwatch UI
FROM python:3.12-slim

WORKDIR /app
COPY ui/streamit_ui.py .

RUN pip install streamlit requests evidently pandas

EXPOSE 8501
CMD ["streamlit", "run", "streamit_ui.py", "--server.port=8501", "--server.enableCORS=false"]
