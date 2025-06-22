FROM python:3.12-slim

WORKDIR /app
COPY streamlit_app.py .

RUN pip install streamlit requests evidently pandas

EXPOSE 8501
CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.enableCORS=false"]
