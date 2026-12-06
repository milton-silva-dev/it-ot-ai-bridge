from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, Any

from plc_simulator import IndustrialPLCSimulator
from database import TelemetryDatabase
from ai_diagnostic import IndustrialAIDiagnosticAgent

app = FastAPI(
    title="IT/OT Industrial AI Bridge API",
    description=(
        "Solução End-to-End de Forward Deployed Engineering (FDE): "
        "coleta telemetria de CLP (OT), persiste em banco SQL (IT) e aciona "
        "diagnóstico inteligente bilíngue (PT/ES) para manutenção preditiva."
    ),
    version="1.0.0",
)

plc = IndustrialPLCSimulator()
db = TelemetryDatabase()
ai_agent = IndustrialAIDiagnosticAgent()

class IngestionResponse(BaseModel):
    record_id: int
    telemetry_packet: Dict[str, Any]
    ai_alert: Dict[str, Any] | None = None

@app.get("/", tags=["Health"])
def health_check():
    """Verifica a disponibilidade da ponte IT/OT e do banco SQL."""
    return {
        "service": "IT/OT Industrial AI Bridge",
        "status": "ONLINE",
        "connected_line": plc.line_id,
    }

@app.post("/telemetry/ingest", response_model=IngestionResponse, tags=["Ingestion & AI"])
def ingest_plc_cycle(
    force_anomaly: bool = Query(False, description="Força uma falha crítica no CLP para teste"),
    language: str = Query("pt", pattern="^(pt|es)$", description="Idioma do diagnóstico IA: 'pt' ou 'es'"),
):
    """
    Executa um ciclo de leitura no CLP, salva no banco SQL e, caso detecte
    status CRITICAL, dispara automaticamente o diagnóstico por Inteligência Artificial.
    """
    packet = plc.read_tags(force_anomaly=force_anomaly)
    record_id = db.insert_telemetry(packet)

    ai_alert = None
    if packet["status"] == "CRITICAL":
        flat_record = {
            "id": record_id,
            "timestamp": packet["timestamp"],
            "line_id": packet["line_id"],
            "status": packet["status"],
            "alarm_code": packet["alarm_code"],
            **packet["telemetry"],
        }
        ai_alert = ai_agent.diagnose_alarm(flat_record, language=language)

    return {
        "record_id": record_id,
        "telemetry_packet": packet,
        "ai_alert": ai_alert,
    }

@app.get("/telemetry/logs", tags=["SQL Queries"])
def list_recent_telemetry(limit: int = Query(10, ge=1, le=100)):
    """Consulta os últimos registros históricos armazenados no banco SQL."""
    return {"count": limit, "data": db.get_recent_logs(limit=limit)}

@app.get("/alarms/critical/diagnose", tags=["AI Diagnostics"])
def diagnose_latest_critical_alarm(
    language: str = Query("pt", pattern="^(pt|es)$", description="Idioma do relatório: 'pt' ou 'es'"),
):
    """Busca o último alarme crítico no banco SQL e retorna o plano de ação gerado pela IA."""
    alarms = db.get_critical_alarms(limit=1)
    if not alarms:
        raise HTTPException(status_code=404, detail="Nenhum alarme crítico registrado no histórico.")
    return ai_agent.diagnose_alarm(alarms[0], language=language)
