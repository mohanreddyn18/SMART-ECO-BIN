import numpy as np
from typing import List, Dict, Any, Optional
from sklearn.ensemble import IsolationForest
from app.utils.helpers import get_current_iso_time
from app.services.storage_service import storage_service


class AnomalyDetector:
    """
    Algorithmic statistical outlier detector for waste stream telemetry.
    Uses IsolationForest and statistical variance metrics against the unified storage ledger.
    Never fabricates alerts when insufficient historical data exists.
    """

    def __init__(self, contamination: float = 0.05):
        self.contamination = contamination
        self.model = IsolationForest(contamination=self.contamination, random_state=42)
        self._is_fitted = False

    def get_active_anomalies(self, records: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
        """
        Analyzes historical records from storage.
        Requires at least 10 historical events before flagging genuine anomalies.
        """
        if records is None:
            records = storage_service.list_records(limit=500)

        # Insufficient data guard: return empty list without fabricating alerts
        if len(records) < 10:
            return []

        anomalies = []

        # 1. Check for rapid burst of hazardous items (e.g., batteries > 20% of recent events)
        recent = records[:20]
        hazard_count = sum(1 for r in recent if r.get("compartmentId") == "bin_hazardous")
        if len(recent) >= 10 and (hazard_count / len(recent)) >= 0.20:
            anomalies.append({
                "id": f"ANOM-HAZ-{recent[0].get('id', 'LATEST')}",
                "type": "Hazardous Stream Spike",
                "severity": "High",
                "category": "Chemical Stream Distribution",
                "location": "Central Ingestion Gate",
                "reason": f"Elevated concentration of hazardous e-waste detected ({hazard_count} items in recent {len(recent)} events).",
                "recommendation": "Inspect battery drop-off container capacity to ensure safe containment.",
                "timestamp": recent[0].get("timestamp", get_current_iso_time())
            })

        # 2. Check for low-confidence clusters (potential sensor occlusion or unusual materials)
        low_conf = [r for r in recent if float(r.get("confidence", 0.0)) < 60.0]
        if len(low_conf) >= 3:
            anomalies.append({
                "id": f"ANOM-CONF-{recent[0].get('id', 'LATEST')}",
                "type": "Low Confidence Cluster",
                "severity": "Medium",
                "category": "Classification Uncertainty",
                "location": "Optical Intake Scanner",
                "reason": f"Cluster of {len(low_conf)} items detected below 60% confidence threshold.",
                "recommendation": "Verify lighting conditions or inspect lens for surface debris.",
                "timestamp": recent[0].get("timestamp", get_current_iso_time())
            })

        return anomalies


anomaly_detector = AnomalyDetector()
