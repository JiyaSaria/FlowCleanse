# Real-Time Data Cleaning Pipeline - Setup & Run Guide

## Prerequisites
- Docker and Docker Compose installed (recommended)
- Python 3.8+
- 8GB+ RAM available
- 10GB+ free disk space

## Option 1: Run with Docker (Recommended)

### Step 1: Start Services
Navigate to the project directory and run:
```bash
docker-compose up -d
```

This will start:
- Zookeeper (for Kafka coordination)
- Kafka broker (data streaming)
- Spark Master (orchestration)
- Spark Worker (data processing)

### Step 2: Verify Services
```bash
docker-compose ps
```

Wait 20-30 seconds for all services to be ready. Check logs:
```bash
docker-compose logs kafka
docker-compose logs spark-master
```

### Step 3: Create Kafka Topic
```bash
docker exec -it kafka kafka-topics --create \
  --topic data-pipeline \
  --bootstrap-server localhost:9092 \
  --partitions 1 \
  --replication-factor 1
```

### Step 4: Install Python Dependencies
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 5: Update Configuration (if needed)
Edit `app/config.py` if using different Kafka/Spark hosts:
```python
class Config:
    KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"  # Change if needed
    SPARK_MASTER_URL = "spark://localhost:7077"  # Change if needed
```

### Step 6: Run Pipeline
```bash
cd app
python app.py
```

### Step 7: Send Sample Data to Kafka
In another terminal:
```bash
docker exec -it kafka kafka-console-producer \
  --topic data-pipeline \
  --bootstrap-server localhost:9092
```

Then paste sample HTML content:
```html
{"url": "https://example.com", "html_content": "<html><body><h1>Medical Report</h1><p>Patient SSN: 123-45-6789</p></body></html>"}
```

---

## Option 2: Run Locally (Without Docker)

This is more complex and requires installing Spark locally.

### Prerequisites
1. Download and install Apache Spark from https://spark.apache.org/downloads.html
2. Set SPARK_HOME environment variable
3. Install Java 8+

### Steps
```bash
# Set up Python
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Update config to use local Spark
# Edit app/config.py:
# SPARK_MASTER_URL = "local[*]"
# KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"

# Start local Kafka or use Kafka Docker container only
# Then run
python app/app.py
```

---

## Monitoring & Troubleshooting

### Check Spark UI
- Master: http://localhost:8080
- Worker: http://localhost:8081
- App: http://localhost:4040

### View Kafka Topics
```bash
docker exec kafka kafka-topics --list --bootstrap-server localhost:9092
```

### Check Service Logs
```bash
docker-compose logs -f kafka
docker-compose logs -f spark-master
```

### Common Issues

**Port Already in Use:**
```bash
# Change docker-compose port mappings or kill process using port
lsof -i :9092
```

**Java Version Issues:**
- Install Java 11+: Kafka requires Java
- Set JAVA_HOME environment variable

**Memory Issues:**
- Increase Docker memory limit
- Edit docker-compose.yml: `SPARK_WORKER_MEMORY: 2G`

---

## Stopping Services
```bash
docker-compose down
```

To remove volumes and start fresh:
```bash
docker-compose down -v
```

---

## Next Steps
1. Modify `data_processing.py` to customize NLP pipeline
2. Add PII patterns in `data_processing.py` for sensitive data
3. Monitor processed data in `clean_data.parquet`
4. Integrate with databases for persistent storage
