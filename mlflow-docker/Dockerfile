FROM python:3.12-slim

RUN pip install mlflow psycopg2-binary

CMD mlflow server \
    --backend-store-uri $POSTGRES_URL \
    --host 0.0.0.0 \
    --port 5001