# 🚀 Real-Time Data Cleaning Pipeline - Quick Start Guide

## ✅ Current Status

The project has been successfully cloned and set up! A **demo version** is running successfully, showing:

- ✅ HTML content cleaning
- ✅ Metadata extraction (titles, paragraphs, headers)
- ✅ PII (Personally Identifiable Information) detection
  - SSN, Email, Phone, Credit Card numbers
- ✅ Automatic PII redaction
- ✅ Output saved to JSON

### Demo Results
Recent test showed successful processing of 2 medical records:
- Record 1: Detected SSN and Email → Auto-redacted
- Record 2: Detected Credit Card → Auto-redacted
- Both records had HTML content successfully cleaned and parsed

---

## 🏃 Running the Project

### Option 1: Run Demo (Ready Now! ⚡)
```bash
cd C:\Users\DELL\AppData\Local\Temp\Real-Time-Data-Cleaning-Pipeline-for-Medical-and-Healthcare-Data
venv\Scripts\python demo.py
```

This runs a simplified version showing all core features without requiring Kafka/Spark.

---

### Option 2: Run Full Pipeline with Docker (Recommended for Production)

**Prerequisites:**
- Docker Desktop installed and running

**Steps:**

1. **Start Services:**
```bash
cd C:\Users\DELL\AppData\Local\Temp\Real-Time-Data-Cleaning-Pipeline-for-Medical-and-Healthcare-Data
docker-compose up -d
```

2. **Wait for Services** (30-45 seconds):
```bash
docker-compose ps
# All should show "Up"
```

3. **Install Dependencies:**
```bash
venv\Scripts\pip install -r requirements.txt
# This downloads PySpark (317MB) - be patient!
```

4. **Create Kafka Topic:**
```bash
docker exec kafka kafka-topics --create \
  --topic data-pipeline \
  --bootstrap-server localhost:9092 \
  --partitions 1 \
  --replication-factor 1
```

5. **Update Config** (if using Docker network):
Edit `app/config.py`:
```python
KAFKA_BOOTSTRAP_SERVERS = "kafka:9092"  # For Docker
SPARK_MASTER_URL = "spark://spark-master:7077"
```

6. **Run Pipeline:**
```bash
cd app
python app.py
```

7. **Send Test Data** (in another terminal):
```bash
docker exec -it kafka kafka-console-producer \
  --topic data-pipeline \
  --bootstrap-server localhost:9092
```

Then paste JSON records:
```json
{"url": "https://example.com", "html_content": "<html><body><h1>Patient Report</h1><p>SSN: 123-45-6789</p></body></html>"}
```

---

### Option 3: Run Full Pipeline Locally

**Prerequisites:**
- Apache Spark installed locally
- Java 11+ installed
- SPARK_HOME environment variable set

**Steps:**

1. **Update Config** (`app/config.py`):
```python
KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
SPARK_MASTER_URL = "local[*]"  # Use all cores
```

2. **Install Dependencies:**
```bash
venv\Scripts\pip install -r requirements.txt
```

3. **Start Kafka** (use Docker just for Kafka):
```bash
docker run -d -p 2181:2181 -p 9092:9092 \
  -e KAFKA_ZOOKEEPER_CONNECT=zookeeper:2181 \
  confluentinc/cp-kafka:7.5.0
```

4. **Run Pipeline:**
```bash
cd app
python app.py
```

---

## 📊 Project Structure

```
Real-Time-Data-Cleaning-Pipeline/
├── app/
│   ├── app.py                 # Entry point
│   ├── config.py              # Configuration (Docker/Cluster)
│   ├── config_local.py        # Configuration (Local testing)
│   ├── pipeline.py            # Main pipeline orchestrator
│   ├── data_ingestion.py      # Kafka consumer
│   ├── data_processing.py     # NLP processing with SparkNLP
│   └── __init__.py
├── demo.py                    # Lightweight demo (no Kafka/Spark needed)
├── requirements.txt           # Python dependencies
├── docker-compose.yml         # Docker services definition
└── SETUP.md                   # Detailed setup guide
```

---

## 🔄 Data Flow

```
Kafka Topic ("data-pipeline")
    ↓
    └─→ DataIngestion (Read from Kafka stream)
        ↓
        └─→ DataProcessing (SparkNLP transforms)
            ├─ Clean HTML content
            ├─ Extract metadata (titles, paragraphs)
            ├─ Detect Named Entities
            ├─ Identify PII (SSN, Email, Phone, CC)
            ├─ Redact sensitive information
            ↓
        └─→ Storage (Parquet format)
            └─→ ./clean_data.parquet
```

---

## 🛠️ What Each Module Does

### `data_ingestion.py`
- Reads streaming data from Kafka topic
- Extracts JSON records with URL and HTML content
- Handles connection failures gracefully

### `data_processing.py`
- Uses SparkNLP for advanced text processing
- DocumentNormalizer: Cleans HTML tags
- RegexMatcher: Extracts titles and paragraphs
- Named Entity Recognition: Identifies people, organizations, locations
- PII Detection: Finds and flags sensitive data
- Redaction: Masks or removes PII

### `pipeline.py`
- Orchestrates data ingestion and processing
- Manages streaming batches
- Writes cleaned data to Parquet format
- Error handling and logging

---

## 📝 Sample Input/Output

### Input (JSON to Kafka):
```json
{
  "url": "https://hospital.com/patient/123",
  "html_content": "<html><body><h1>Medical Report</h1><p>Patient SSN: 123-45-6789</p><p>Email: patient@example.com</p></body></html>"
}
```

### Output (Parquet/Processed):
```json
{
  "url": "https://hospital.com/patient/123",
  "cleaned_text": "Medical Report Patient SSN: [SSN_REDACTED] Email: [EMAIL_REDACTED]",
  "pii_detected": {
    "SSN": ["123-45-6789"],
    "Email": ["patient@example.com"]
  },
  "metadata": {
    "title": "Medical Report",
    "paragraphs": ["Patient SSN: ...", "Email: ..."]
  }
}
```

---

## 🔍 Monitoring & Troubleshooting

### View Spark UI
- Master: http://localhost:8080
- Worker: http://localhost:8081
- Application: http://localhost:4040

### Check Docker Services
```bash
# View logs
docker-compose logs -f kafka
docker-compose logs -f spark-master

# Check running services
docker-compose ps

# Stop services
docker-compose down
```

### Check Kafka Topics
```bash
docker exec kafka kafka-topics --list --bootstrap-server localhost:9092
```

### Common Issues

**Issue: Docker daemon not running**
- Solution: Start Docker Desktop

**Issue: Port already in use (9092, 8080, etc.)**
- Solution: Change port mappings in docker-compose.yml or kill process using port

**Issue: PySpark download too slow**
- Solution: Use pre-built wheels or upgrade pip: `pip install --upgrade pip`

**Issue: Memory errors**
- Solution: Increase Docker memory limit (Settings → Resources → Memory)

---

## 🎯 Next Steps

1. **Run Demo** → Understand the pipeline flow (5 minutes)
2. **Setup Docker** → Get full Kafka/Spark environment (15-20 minutes)
3. **Run Full Pipeline** → Process real streaming data (varies)
4. **Customize Processing** → Modify data_processing.py for your needs

---

## 📚 Resources

- [Apache Spark Documentation](https://spark.apache.org/docs/latest/)
- [SparkNLP Documentation](https://nlp.johnsnowlabs.com/)
- [Kafka Documentation](https://kafka.apache.org/documentation/)
- [Parquet Format](https://parquet.apache.org/)

---

## 🤝 Support

If you encounter issues:
1. Check the logs: `docker-compose logs`
2. Verify network connectivity: `docker network ls`
3. Ensure ports are available: `netstat -ano | findstr :9092`
4. Check Python/Java versions: `python --version`, `java -version`

---

**Status: ✅ Project Ready to Run**
- Demo mode working
- Docker setup available
- All core features implemented
