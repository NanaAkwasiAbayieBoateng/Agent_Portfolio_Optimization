from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from brain_agent import run_agent_query
import uvicorn

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <script src="https://cdn.tailwindcss.com"></script>
    <body class="bg-black text-gray-100 min-h-screen">
        <div class="max-w-6xl mx-auto p-10 grid grid-cols-4 gap-8">
            
            <div class="col-span-1 bg-gray-900 border border-gray-800 p-6 rounded-lg">
                <h3 class="text-teal-500 text-xs font-bold uppercase tracking-widest mb-4">Agent Memory</h3>
                <div class="text-xs text-gray-400 space-y-4">
                    <p>• User Risk: Moderate-High</p>
                    <p>• Last Rebalance: Feb 1st</p>
                    <p>• Bias: Bullish on Semi-conductors</p>
                </div>
            </div>

            <div class="col-span-3 bg-gray-900 border border-gray-800 p-8 rounded-lg">
                <h2 class="text-xl font-mono text-teal-400 mb-6 font-bold">PORTFOLIO_OS // MEMORY_ENABLED</h2>
                <div id="chatHistory" class="h-96 overflow-y-auto mb-6 p-4 bg-black border border-gray-800 font-mono text-xs text-green-500 space-y-2">
                    </div>
                <div class="flex gap-4">
                    <input id="cmd" class="flex-1 bg-black border border-gray-700 p-3 rounded font-mono text-teal-400 focus:outline-none focus:border-teal-500" placeholder="Type a command...">
                    <button onclick="execute()" class="bg-teal-600 hover:bg-teal-500 px-8 py-2 rounded text-black font-bold font-mono">SEND</button>
                </div>
            </div>
        </div>
        <script>
            async function execute() {
                const cmd = document.getElementById('cmd');
                const chat = document.getElementById('chatHistory');
                const userMsg = cmd.value;
                cmd.value = "";
                
                chat.innerHTML += `<div class="text-gray-500">[USER]: ${userMsg}</div>`;
                const res = await fetch(`/ask?q=${encodeURIComponent(userMsg)}`);
                const data = await res.json();
                chat.innerHTML += `<div class="text-teal-400">[AGENT]: ${data.result}</div>`;
                chat.scrollTop = chat.scrollHeight;
            }
        </script>
    </body>
    """


@app.get("/ask")
async def ask(q: str):
    res = run_agent_query(q)
    return {"result": res}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
