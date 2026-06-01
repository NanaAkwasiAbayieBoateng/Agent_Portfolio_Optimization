import os
import sqlite3
from typing import List
from pydantic import BaseModel, Field
from langchain_community.chat_models import ChatOllama
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain.memory import ConversationBufferMemory
from langchain.tools import StructuredTool
from langchain import hub
from agent_logic import calculate_min_vol_weights

DB_FILE = "portfolio_agent.db"

def init_sqlite_db():
    if not os.path.exists(DB_FILE):
        conn = sqlite3.connect(DB_FILE)
        conn.close()

class OptimizationInputSchema(BaseModel):
    tickers: List[str] = Field(description="List of asset tickers to analyze, e.g., ['QQQ', 'SMH', 'VTI']")
    period: str = Field(default="2y", description="Historical backtest data range window lookback. Valid options: '1y', '2y', '5y', '10y'")

def get_agent_executor(session_id: str) -> AgentExecutor:
    init_sqlite_db()
    
    # Instantiate local Ollama server connectivity parameters
    llm = ChatOllama(
        model="llama3.1",
        temperature=0.0,
        num_ctx=8192,
    )
    
    tools = [
        StructuredTool.from_function(
            func=calculate_min_vol_weights,
            name="PortfolioBacktestOptimizer",
            description="Calculates optimized allocations constrained to beat the S&P 500 on a risk-adjusted basis (Sharpe Ratio) over a duration window.",
            args_schema=OptimizationInputSchema
        )
    ]
    
    prompt = hub.pull("hwchase17/openai-tools-agent")
    
    message_history = SQLChatMessageHistory(
        session_id=session_id,
        connection_string=f"sqlite:///{DB_FILE}"
    )
    
    memory = ConversationBufferMemory(
        chat_memory=message_history, 
        memory_key="chat_history", 
        return_messages=True
    )
    
    agent = create_openai_tools_agent(llm, tools, prompt)
    return AgentExecutor(
        agent=agent, 
        tools=tools, 
        memory=memory,
        verbose=True,
        handle_parsing_errors=True
    )