FROM python:3.11-slim

WORKDIR src

COPY ./requirements.txt ./requirements.txt
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r ./requirements.txt

COPY ./src .