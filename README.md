# SwiftShip – Intelligent Logistics Business Assistant (AIM414)

## Run (Python 3.11+)
    pip install -r requirements.txt
    cp .env.example .env     # set MODEL and API keys
    python agent.py          # chat
    python run_scenarios.py  # 8 test scenarios -> scenario_results.md
    python eval_rag.py       # chunk size / k comparison
    python evaluate.py       # delay model metrics
On Colab use SwiftShip_Colab.ipynb and upload this project as a zip.

## Architecture
```mermaid
flowchart LR
U[User] --> A[LangChain agent + memory]
A --> M[MCP server, stdio] --> D[(Train.csv + Random Forest)]
A --> R[search_policies] --> V[(Chroma)]
A --> W[search_competitors: Tavily]
A --> H{Human approval} --> T[create_ticket]
```
MCP server: stdio transport; tools get_shipment, predict_delay_risk, delay_stats.
The agent starts it itself; to start it alone: `python mcp_server.py`.

## Data
E-commerce shipping data (10,999 rows) in data/Train.csv. Target 1 = NOT on time.

## RAG
13 sample policies, chunk 500 / overlap 80, all-MiniLM-L6-v2, k=3.

## AI assistance
Code, sample policies and report drafts were generated with Claude (AI) and reviewed by the team.
