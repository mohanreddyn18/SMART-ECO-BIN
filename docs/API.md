# RJ 147 — EcoSort AI API Documentation

The backend service is powered by FastAPI and listens by default at `http://127.0.0.1:8000`.
All public endpoints are documented with OpenAPI schemas at `/docs`.

---

## Endpoint Summary

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health status and pure-software validation |
| `POST` | `/api/predict` | Upload image for MobileNetV2 waste classification |
| `GET` | `/api/history` | Retrieve classification audit records |
| `GET` | `/api/analytics` | Macro waste distribution and 7-day intake volume |
| `GET` | `/api/sanitation` | Software-computed sanitation intelligence posture |
| `GET` | `/api/anomalies` | Detected telemetry anomalies from Isolation Forest |
| `GET` | `/api/predictive-insights`| Data sufficiency audit and volume projections |
| `POST` | `/api/wasteai` | Query conversational recycling assistant |
| `POST` | `/api/sanitationai` | Grounded administrative AI telemetry queries |

---

## Detailed Specifications

### 1. Health Check
- **Route:** `GET /health`
- **Response:**
  ```json
  {
    "status": "healthy",
    "service": "EcoSort AI API Gateway",
    "version": "1.0.0",
    "mode": "Software-Only (Pure Computational Intelligence)",
    "hardware_sensors": false
  }
  ```

### 2. Waste Classification Inference
- **Route:** `POST /api/predict`
- **Content-Type:** `multipart/form-data`
- **Parameters:** `file` (Binary image file: JPEG, PNG, or WEBP; Max 10MB)
- **Response:**
  ```json
  {
    "predictedClass": "plastic",
    "confidence": 96.82,
    "wasteType": "Recyclable / Dry Waste",
    "recommendation": "Empty and rinse container. Place in Blue Plastic Recycling Bin.",
    "disposalBin": "Blue Plastic Recycling Bin",
    "timestamp": "2026-09-25T11:42:00Z",
    "model": "MobileNetV2 (PyTorch) 95.75% Test Acc",
    "isDemo": false
  }
  ```

### 3. Data-driven Sanitation Intelligence
- **Route:** `GET /api/sanitation`
- **Response:**
  ```json
  {
    "currentStatus": "GOOD",
    "reason": "Waste segregation practices are within nominal statistical bounds.",
    "lastUpdated": "2026-09-25T11:45:00Z",
    "supportingIndicators": [
      {
        "indicator": "Segregation Accuracy Ratio",
        "value": "94.8%",
        "threshold": "≥ 85.0%",
        "status": "NORMAL"
      }
    ],
    "locationSignals": [
      {
        "department": "Cafeteria Wing A",
        "dominantCategory": "Organic / Wet",
        "activityLevel": "High",
        "status": "OPTIMAL"
      }
    ],
    "recommendations": [
      "Maintain standard bi-daily clearance schedule for organic streams."
    ]
  }
  ```

### 4. Anomaly Detection
- **Route:** `GET /api/anomalies`
- **Response:**
  ```json
  {
    "status": "Monitored",
    "totalAnomalies": 2,
    "algorithm": "IsolationForest (Scikit-Learn, Contamination=0.05)",
    "anomalies": [
      {
        "id": "ANOM-104",
        "type": "Sudden Intake Frequency Spike",
        "severity": "High",
        "location": "Cafeteria Wing A",
        "reason": "Classification volume surged +185% over baseline.",
        "recommendation": "Verify campus event; schedule supplemental organic clearance.",
        "timestamp": "2026-09-25T11:05:00Z"
      }
    ]
  }
  ```

### 5. Predictive Insights
- **Route:** `GET /api/predictive-insights`
- **Policy:** Requires ≥ 5,000 samples and ≥ 30 days of continuous telemetry.
- **Response (< Threshold):**
  ```json
  {
    "sufficientData": false,
    "currentSamples": 2265,
    "requiredSamples": 5000,
    "observationDays": 14,
    "requiredDays": 30,
    "message": "Insufficient historical data for reliable prediction.",
    "projections": null
  }
  ```
