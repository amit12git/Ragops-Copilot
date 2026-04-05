# RAGOps Copilot

A Python + React incident analysis web app that:

1. Accepts three folder paths from the user:
   - logs
   - wiki
   - Slack/Teams exports
2. Performs pre-analysis during ingestion
3. Chunks and embeds content
4. Stores vectors in Pinecone
5. Stores pre-analysis summaries in Redis cache
6. Searches the vector DB before calling the LLM
7. Sends retrieved context + pre-analysis into OpenAI
8. Returns strict JSON output
9. Optionally executes controlled operational tools like `restart_pod`

## Architecture

- **Frontend:** React + Vite
- **Backend:** FastAPI
- **Vector DB:** Pinecone
- **Cache:** Redis
- **LLM + embeddings:** OpenAI
- **Action layer:** MCP-style HTTP adapter to your internal services

## Flow

### Step 1: Ingestion / pre-analysis
User enters 3 folder paths.
Backend scans files, chunks them, creates embeddings, stores them in Pinecone.
At the same time, it runs a lightweight pre-analysis for known patterns like timeout, OOM, auth, DB, and K8s restart issues.
That pre-analysis is cached in Redis.

### Step 2: Retrieval before LLM
User asks an incident question.
Backend embeds the query, searches Pinecone, retrieves the top K chunks, loads cached pre-analysis, and only then calls OpenAI.

### Step 3: Structured JSON output
The LLM must return JSON matching the schema in `app/models.py -> StructuredAnalysis`.

### Step 4: Controlled actions
If the model recommends an action such as `restart_pod`, the frontend can call `/api/tools/execute`, which forwards to your own service gateway.

## Example JSON output

```json
{
  "issue_title": "Payments pods are repeatedly restarting after memory pressure",
  "severity": "high",
  "service": "payments",
  "suspected_root_causes": [
    {
      "summary": "Container memory limit too low for current workload",
      "confidence": 0.86,
      "supporting_evidence": [
        "Multiple log chunks contain OOMKilled",
        "Slack export mentions new traffic spike after deployment"
      ]
    }
  ],
  "blast_radius": "Payment checkout requests are intermittently failing",
  "timeline_summary": "Errors increased after the 14:05 deployment and pod restarts started within 3 minutes.",
  "user_impact": "Customers may fail checkout or experience long delays.",
  "recommended_actions": [
    {
      "action_id": "act-001",
      "tool": "restart_pod",
      "description": "Restart the unhealthy payments pod",
      "risk": "medium",
      "parameters": {
        "namespace": "prod",
        "pod_name": "payments-7f8c8b8d6b-abcde"
      }
    }
  ],
  "follow_up_questions": [
    "Was there a memory limit change in the last deployment?"
  ],
  "final_recommendation": "Scale the deployment and inspect memory usage before repeated manual restarts."
}
```

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Docker Compose
```bash
docker compose up --build
```

## What you should add next

- real file watchers for incremental ingestion
- proper Slack/Teams export parsers
- RBAC + approval gate before tool execution
- audit logging for every model-suggested action
- PII scrubbing before embedding
- source citations in the final analysis
- a deployment timeline view in the UI
- confidence thresholds before enabling any production action

## Important note
This scaffold gives you the end-to-end project structure and core flow. The action layer is intentionally conservative and should only call internal tools that are authenticated, authorized, and audited.
