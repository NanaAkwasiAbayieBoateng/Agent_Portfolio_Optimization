import os
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, status, Security
from fastapi.security import APIKeyHeader
from brain_agent import get_agent_executor

# Load variables from the .env file
load_dotenv()

app = FastAPI(title="Sovereign Portfolio Management OS")

API_KEY_NAME = "X-API-KEY"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=True)

async def verify_api_key(api_key: str = Security(api_key_header)):
    # This now pulls ONLY from the system environment/env file
    expected_key = os.getenv("AGENT_API_KEY")
    
    if not expected_key:
        raise HTTPException(status_code=500, detail="Server configuration error: API Key not set.")
    if api_key != expected_key:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API Key.")
    return api_key



@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Portfolio OS // Risk-Adjusted Optimizer</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-black text-gray-100 min-h-screen font-mono flex flex-col justify-between">
        <header class="border-b border-gray-800 p-4 bg-gray-950 flex justify-between items-center">
            <div class="flex items-center gap-3">
                <div class="h-3 w-3 rounded-full bg-emerald-500 animate-pulse"></div>
                <h1 class="text-emerald-400 font-bold tracking-wider text-sm">PORTFOLIO_OS // SHARPE_MAX_CORE</h1>
            </div>
            <div class="text-xs text-gray-500">DATABASE: SQLite // METRIC: Risk-Adjusted Return (Sharpe)</div>
        </header>

        <main class="max-w-5xl w-full mx-auto p-6 flex-1 grid grid-cols-4 gap-6 items-stretch">
            <div class="col-span-1 space-y-4">
                <div class="bg-gray-950 border border-gray-800 p-4 rounded shadow-md">
                    <h3 class="text-emerald-500 text-xs font-bold uppercase tracking-widest mb-2">Constraint Metrics</h3>
                    <div class="text-xs text-gray-400 space-y-2">
                        <p>• Baseline: <span class="text-teal-400">S&P 500 (SPY)</span></p>
                        <p>• Threshold: <span class="text-teal-400">Portfolio Sharpe &ge; SPY Sharpe</span></p>
                        <p>• Floor Allocation: <span class="text-teal-400">5% per Asset</span></p>
                    </div>
                </div>
            </div>

            <div class="col-span-3 bg-gray-950 border border-gray-800 p-6 rounded flex flex-col justify-between shadow-lg">
                <div id="chatDisplay" class="h-[450px] overflow-y-auto mb-4 p-4 bg-black border border-gray-900 rounded space-y-4 text-xs">
                    <div class="text-emerald-500 font-semibold">[SYSTEM]: Local risk-adjustment engine online. Enter an allocation matrix command.</div>
                </div>
                
                <div class="flex gap-3">
                    <input id="userQuery" type="text" 
                           class="flex-1 bg-black border border-gray-800 p-3 rounded font-mono text-teal-400 text-sm focus:outline-none focus:border-emerald-500 transition-colors" 
                           placeholder="Ex: Evaluate portfolio for QQQ and SMH over a 5y window...">
                    <button onclick="submitQuery()" 
                            class="bg-emerald-600 hover:bg-emerald-500 px-6 py-3 rounded text-black font-bold text-sm tracking-wider transition-colors">
                        EXECUTE
                    </button>
                </div>
            </div>
        </main>

        <footer class="border-t border-gray-900 p-3 bg-gray-950 text-center text-[10px] text-gray-600">
            Sovereign Architecture OS &copy; 2026 // Risk-Adjusted Asset Core
        </footer>

        <script>
            async function submitQuery() {
                const inputEl = document.getElementById('userQuery');
                const displayEl = document.getElementById('chatDisplay');
                const query = inputEl.value.trim();
                if (!query) return;

                displayEl.innerHTML += `<div class="text-gray-400 font-medium"><span class="text-teal-500">[USER]:</span> ${query}</div>`;
                inputEl.value = "";
                displayEl.scrollTop = displayEl.scrollHeight;

                const loadId = "load_" + Date.now();
                displayEl.innerHTML += `<div id="${loadId}" class="text-gray-600 animate-pulse">[AGENT]: Running risk-adjusted matrix calculations relative to S&P 500 via Ollama...</div>`;
                displayEl.scrollTop = displayEl.scrollHeight;

                try {
                    const res = await fetch(`/v1/portfolio/rebalance?query=${encodeURIComponent(query)}&session_id=local_windows_user`, {
                        method: 'POST',
                        headers: { 'X-API-KEY': 'local_dev_secret_key' }
                    });
                    const data = await res.json();
                    document.getElementById(loadId).remove();

                    if(res.ok) {
                        displayEl.innerHTML += `<div class="text-emerald-400 leading-relaxed"><span class="text-emerald-500 font-bold">[AGENT]:</span> ${data.output.replace(/\\n/g, '<br>')}</div>`;
                    } else {
                        displayEl.innerHTML += `<div class="text-red-500">[ERROR]: Failed execution. ${data.detail}</div>`;
                    }
                } catch (err) {
                    document.getElementById(loadId).remove();
                    displayEl.innerHTML += `<div class="text-red-500">[CONNECTION ERROR]: Ensure your local web server and Ollama are active.</div>`;
                }
                displayEl.scrollTop = displayEl.scrollHeight;
            }
        </script>
    </body>
    </html>
    """

@app.post("/v1/portfolio/rebalance", status_code=status.HTTP_200_OK)
async def trigger_portfolio_rebalance(query: str, session_id: str = "local_windows_user", authenticated: str = Depends(verify_api_key)):
    try:
        executor = get_agent_executor(session_id=session_id)
        response = await executor.ainvoke({"input": query})
        return {
            "status": "success",
            "session_id": session_id,
            "output": response["output"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An exception occurred within the local network run: {str(e)}"
        )