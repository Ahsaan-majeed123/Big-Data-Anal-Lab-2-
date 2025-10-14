FROM python:3.9-slim

WORKDIR /app

# Install system dependencies for Hadoop client
RUN apt-get update && apt-get install -y \
    openjdk-11-jdk \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set JAVA_HOME
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create HDFS data directory
RUN mkdir -p /hdfs-data

CMD ["python", "main.py"]