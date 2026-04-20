from langchain.memory import ConversationBufferMemory
from langchain.agents import initialize_agent, Tool, AgentType
from langchain_openai import ChatOpenAI
from agent_logic import calculate_min_vol_weights
from langchain_community.tools import DuckDuckGoSearchRun

# Initialize LLM via Ollama
llm = ChatOpenAI(base_url="http://localhost:11434/v1", api_key="ollama", model="llama3")

# SETUP MEMORY: This stores the history of the conversation
# For a production agent, use 'SQLChatMessageHistory' to save to a local database
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

search = DuckDuckGoSearchRun()

tools = [
    Tool(
        name="PortfolioOptimizer",
        func=lambda t: calculate_min_vol_weights(t.split(",")),
        description="Calculates optimal weights. Input: 'VOO,QQQ,SMH'"
    ),
    Tool(
        name="MarketSearch",
        func=search.run,
        description="Search for current financial news and economic data."
    )
]

# Initialize Agent with Memory
agent_executor = initialize_agent(
    tools, 
    llm, 
    agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION, # Note the change to 'CONVERSATIONAL'
    verbose=True,
    memory=memory,
    handle_parsing_errors=True
)

def run_agent_query(query):
    # The agent now automatically injects previous 'chat_history' into the prompt
    return agent_executor.run(input=query)
