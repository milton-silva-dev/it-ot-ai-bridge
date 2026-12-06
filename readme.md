# 🏭 IT/OT Industrial AI Bridge — Predictive Telemetry & Bilingual Diagnostic Agent

Solução **End-to-End** desenvolvida sob a arquitetura de **Forward Deployed Engineering (FDE)** para conectar dados do chão de fábrica (**OT** - CLPs/Sensores) à camada corporativa (**IT** - Banco SQL, API REST e Inteligência Artificial Generativa), gerando planos de ação imediatos em **Português (PT)** e **Espanhol (ES)**.

---

## 🎯 Problema de Negócio (Contexto Real)
Em linhas de produção contínua (alimentos, bebidas, farmacêutica), alarmes críticos de CLPs (como sobreaquecimento ou vibração excessiva em motores) frequentemente geram paradas não programadas (*downtime*) porque:
1. Os dados ficam isolados na rede industrial sem histórico estruturado para análise rápida.
2. Operadores e técnicos de turno precisam consultar manuais extensos sob pressão para decidir a ação corretiva.

## ⚙️ Arquitetura da Solução
```text
[CLP / Sensores (OT)] ──▶ [Ingestão & Validação] ──▶ [Banco SQL (IT)] ──▶ [Agente IA (Gemini 3.5)] ──▶ [API REST / Swagger]
  plc_simulator.py             api.py                 database.py          ai_diagnostic.py           Plano de Ação (PT/ES)
```

### Diferenciais de Engenharia (Produção)
* **Resiliência (Edge Fallback):** Caso a conexão externa com a API do LLM caia ou não haja chave configurada, o sistema alterna automaticamente para um motor de regras determinístico baseado na norma **ISO 10816**, garantindo *zero downtime*.
* **Suporte Bilíngue Nativo (PT/ES):** Diagnósticos técnicos gerados sob demanda em Português ou Espanhol para operações na América Latina.
* **Segurança de Credenciais:** Gerenciamento via variáveis de ambiente (`.env`), mantendo chaves fora do controle de versão.

---

## 🚀 Como Executar Localmente

### 1. Clonar o repositório e ativar o ambiente virtual
```bash
git clone https://github.com
cd it-ot-ai-bridge
python -m venv venv
# No Windows:
.\venv\Scripts\Activate.ps1
```

### 2. Instalar dependências
```bash
pip install -r requirements.txt
```

### 3. Configurar chave de API (Opcional — sem chave roda em Modo Resiliente)
Copie o arquivo `.env.example` para `.env` e insira sua chave do Google AI Studio:
```env
GEMINI_API_KEY=sua_chave_aqui
```

### 4. Iniciar a API REST e abrir a documentação interativa
```bash
uvicorn api:app --reload
```
Acesse no navegador: **`http://127.0.0`** para testar a ingestão de ciclos do CLP (`force_anomaly=true`) e o diagnóstico em `pt` ou `es`.

---

## 👨‍💻 Autor
**Milton Rogério Faria da Silva**  
*Forward Deployed Engineer (FDE) | Integração IT/OT | Engenharia de Software (2027) | Pós-graduado em Engenharia de Dados & IA*  
GitHub: `@milton-silva-dev`
