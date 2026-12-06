import os
from typing import Dict, Any
from dotenv import load_dotenv
from google import genai
from database import TelemetryDatabase

load_dotenv()

class IndustrialAIDiagnosticAgent:
    """
    Agente de IA para análise de falhas industriais (IT/OT) com suporte bilíngue (PT/ES).
    Utiliza o SDK oficial Google GenAI (Gemini 2.5 Flash) quando GEMINI_API_KEY está ativa
    e mantém fallback determinístico para operação resiliente offline.
    """

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=self.api_key) if self.api_key else None

    def _build_prompt(self, record: Dict[str, Any], language: str) -> str:
        lang_instruction = (
            "Responda em Português técnico e objetivo."
            if language.lower() == "pt"
            else "Responde en Español técnico y objetivo."
        )
        return f"""
        Você é um Engenheiro de Confiabilidade e Automação Industrial (FDE).
        Analise o evento crítico abaixo coletado do CLP e gere um plano de ação rápido:

        - Linha: {record['line_id']}
        - Timestamp: {record['timestamp']}
        - Código de Alarme: {record['alarm_code']}
        - Temperatura do Motor: {record['motor_temp_celsius']} °C (Nominal: 62°C)
        - Vibração (ISO 10816): {record['vibration_mm_s']} mm/s (Nominal: 1.8 mm/s)
        - Corrente Elétrica: {record['motor_current_amp']} A (Nominal: 18.5 A)

        {lang_instruction}
        Estruture a resposta em: 1) Causa Raiz Provável, 2) Risco Operacional, 3) Ação Imediata Recomendada.
        """

    def _fallback_engineering_analysis(self, record: Dict[str, Any], language: str) -> str:
        alarm = record["alarm_code"]
        temp = record["motor_temp_celsius"]
        vib = record["vibration_mm_s"]
        curr = record["motor_current_amp"]

        if language.lower() == "es":
            return (
                f"[DIAGNÓSTICO IA - MODO RESILIENTE | {record['line_id']}]\n"
                f"1) Causa Raíz Probable: Anomalía crítica ({alarm}) con {vib} mm/s, {temp}°C y {curr}A.\n"
                f"2) Riesgo Operacional: Riesgo de parada no programada de línea.\n"
                f"3) Acción Inmediata: Inspeccionar motor/acoplamiento y ajustar consigna en el PLC."
            )

        return (
            f"[DIAGNÓSTICO IA - MODO RESILIENTE | {record['line_id']}]\n"
            f"1) Causa Raiz Provável: Anomalia crítica ({alarm}) com {vib} mm/s, {temp}°C e {curr}A.\n"
            f"2) Risco Operacional: Risco de parada não programada da linha (OEE).\n"
            f"3) Ação Imediata: Inspecionar motor/acoplamento e reduzir setpoint no CLP."
        )

    def diagnose_alarm(self, record: Dict[str, Any], language: str = "pt") -> Dict[str, Any]:
        if record.get("status") != "CRITICAL":
            msg = (
                "Operação nominal. Nenhuma intervenção corretiva necessária."
                if language == "pt"
                else "Operación nominal. No se requiere intervención correctiva."
            )
            return {"record_id": record.get("id"), "language": language, "mode": "NOMINAL", "diagnostic": msg}

        if self.client:
            try:
                prompt = self._build_prompt(record, language)
                response = self.client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                )
                analysis = response.text
                mode = "LLM_GEMINI_LIVE"
            except Exception as e:
                analysis = self._fallback_engineering_analysis(record, language)
                mode = f"FALLBACK_ENGINEERING_RULES ({type(e).__name__}: {e})"
        else:
            analysis = self._fallback_engineering_analysis(record, language)
            mode = "RESILIENT_EDGE_ENGINE"

        return {
            "record_id": record.get("id"),
            "line_id": record.get("line_id"),
            "alarm_code": record.get("alarm_code"),
            "language": language.upper(),
            "mode": mode,
            "diagnostic": analysis,
        }

if __name__ == "__main__":
    db = TelemetryDatabase()
    agent = IndustrialAIDiagnosticAgent()

    critical_events = db.get_critical_alarms(limit=1)
    if not critical_events:
        print("Nenhum alarme crítico encontrado no banco ainda.")
    else:
        event = critical_events[0]
        res_pt = agent.diagnose_alarm(event, language="pt")
        print(f"=== MODO EXECUTADO: {res_pt['mode']} ===")
        print(res_pt["diagnostic"])
