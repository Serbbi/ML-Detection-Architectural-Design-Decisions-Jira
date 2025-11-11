FROM mambaorg/micromamba:debian12-slim

WORKDIR /app

USER root
RUN mkdir -p /app && chmod -R 777 /app

COPY environment.yml .

COPY data_validator.py .

RUN micromamba install -y -n base -f environment.yml && micromamba clean --all --yes

