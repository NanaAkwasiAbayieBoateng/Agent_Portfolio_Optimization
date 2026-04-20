from prefect import flow, task
from brain_agent import run_agent_query

@task
def monthly_ai_audit():
    prompt = "Perform a monthly market audit. Search for the latest Federal Reserve news and inflation data. Then, calculate the optimal weights for VOO, QQQ, and SMH. Provide a final recommendation."
    report = run_agent_query(prompt)
    print(f"REPORT GENERATED: {report}")
    # Here you would add Apprise notifications to send this to your phone

@flow(name="Autonomous Portfolio Agent")
def main_flow():
    monthly_ai_audit()

if __name__ == "__main__":
    main_flow.serve(name="portfolio-agent-deployment", cron="0 0 1 * *")
