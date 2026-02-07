FROM python:3.9-slim-buster

# Instalar Java (Necessário para o JADX)
RUN apt-get update && apt-get install -y openjdk-11-jre wget unzip

# Instalar JADX
RUN wget https://github.com/skylot/jadx/releases/download/v1.4.7/jadx-1.4.7.zip && \
    unzip jadx-1.4.7.zip -d /opt/jadx && \
    ln -s /opt/jadx/bin/jadx /usr/local/bin/jadx

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

CMD ["gunicorn", "-b", "0.0.0.0:10000", "app:app"]
