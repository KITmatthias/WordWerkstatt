#Base: Slim Linux with Python 3.12
FROM python:3.12-slim

#Install Timezone Data for correct time handling
RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

#Programm Setup
ENV TZ=Europe/Vienna \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    WORDWERKSTATT_DATEN=/daten \
    PORT=8080

#Operating Folder inside the Container
WORKDIR /app

#Install requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#User Setup
RUN useradd --uid 1000 --create-home werkstatt \
 && mkdir /daten \
 && chown werkstatt:werkstatt /daten

#Copy the Application Code
COPY . .

#Switch to non-root user
USER werkstatt

#Create a volume for persistent data storage
VOLUME /daten

#Expose the Port
EXPOSE $PORT

#Healthcheck to ensure the application is running
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/', timeout=4)"

#Start the Application
CMD ["python", "starten.py"]