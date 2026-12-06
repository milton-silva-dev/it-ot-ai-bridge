import sqlite3
from typing import Dict, Any, List
from plc_simulator import IndustrialPLCSimulator

DB_NAME = "industrial_telemetry.db"

class TelemetryDatabase:
    """
    Camada de persistência SQL (IT) que recebe e armazena os pacotes
    coletados do chão de fábrica (OT).
    """

    def __init__(self, db_name: str = DB_NAME):
        self.db_name = db_name
        self._create_table()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def _create_table(self):
        query = """
        CREATE TABLE IF NOT EXISTS telemetry_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            line_id TEXT NOT NULL,
            status TEXT NOT NULL,
            alarm_code TEXT NOT NULL,
            motor_temp_celsius REAL NOT NULL,
            vibration_mm_s REAL NOT NULL,
            motor_current_amp REAL NOT NULL
        );
        """
        with self._get_connection() as conn:
            conn.execute(query)
            conn.commit()

    def insert_telemetry(self, packet: Dict[str, Any]) -> int:
        """Insere um pacote de leitura do CLP no banco SQL e retorna o ID gerado."""
        query = """
        INSERT INTO telemetry_logs (
            timestamp, line_id, status, alarm_code,
            motor_temp_celsius, vibration_mm_s, motor_current_amp
        ) VALUES (?, ?, ?, ?, ?, ?, ?);
        """
        telemetry = packet["telemetry"]
        values = (
            packet["timestamp"],
            packet["line_id"],
            packet["status"],
            packet["alarm_code"],
            telemetry["motor_temp_celsius"],
            telemetry["vibration_mm_s"],
            telemetry["motor_current_amp"],
        )
        with self._get_connection() as conn:
            cursor = conn.execute(query, values)
            conn.commit()
            return cursor.lastrowid

    def get_recent_logs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Consulta os últimos registros gravados no banco."""
        query = "SELECT * FROM telemetry_logs ORDER BY id DESC LIMIT ?;"
        with self._get_connection() as conn:
            rows = conn.execute(query, (limit,)).fetchall()
            return [dict(row) for row in rows]

    def get_critical_alarms(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Filtra apenas eventos críticos para análise da Inteligência Artificial."""
        query = """
        SELECT * FROM telemetry_logs
        WHERE status = 'CRITICAL'
        ORDER BY id DESC LIMIT ?;
        """
        with self._get_connection() as conn:
            rows = conn.execute(query, (limit,)).fetchall()
            return [dict(row) for row in rows]

if __name__ == "__main__":
    plc = IndustrialPLCSimulator()
    db = TelemetryDatabase()

    print("Coletando 5 leituras do CLP e gravando no banco SQL...\n")
    for _ in range(5):
        reading = plc.read_tags()
        record_id = db.insert_telemetry(reading)
        print(f"Registro #{record_id} salvo | Status: {reading['status']} | Alarme: {reading['alarm_code']}")

    print("\n--- Últimos registros consultados do SQL ---")
    for log in db.get_recent_logs(5):
        print(log)
