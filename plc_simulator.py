import random
import time
from datetime import datetime, timezone
from typing import Dict, Any

class IndustrialPLCSimulator:
    def __init__(self, line_id: str = "LINE-01-ENVASE"):
        self.line_id = line_id
        self.base_temp = 62.0
        self.base_vibration = 1.8
        self.base_current = 18.5

    def read_tags(self, force_anomaly: bool = False) -> Dict[str, Any]:
        is_fault = force_anomaly or (random.random() < 0.25)

        if is_fault:
            temperature = round(random.uniform(86.0, 98.5), 2)
            vibration = round(random.uniform(5.2, 8.9), 2)
            current = round(random.uniform(24.0, 29.5), 2)
            alarm_code = random.choice(["ALM_204_OVERHEAT", "ALM_309_HIGH_VIBRATION"])
            status = "CRITICAL"
        else:
            temperature = round(self.base_temp + random.uniform(-2.5, 3.5), 2)
            vibration = round(self.base_vibration + random.uniform(-0.3, 0.5), 2)
            current = round(self.base_current + random.uniform(-1.0, 1.2), 2)
            alarm_code = "OK_000"
            status = "RUNNING"

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "line_id": self.line_id,
            "status": status,
            "alarm_code": alarm_code,
            "telemetry": {
                "motor_temp_celsius": temperature,
                "vibration_mm_s": vibration,
                "motor_current_amp": current,
            },
        }

if __name__ == "__main__":
    plc = IndustrialPLCSimulator()
    print(f"Iniciando leitura de tags do CLP [{plc.line_id}]...\n")
    for cycle in range(1, 6):
        data = plc.read_tags()
        print(f"Ciclo {cycle}: {data}")
        time.sleep(1)
