FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV WORDWERKSTATT_DATEN=/daten PORT=8080
VOLUME /daten
EXPOSE 8080
CMD ["python", "starten.py"]
