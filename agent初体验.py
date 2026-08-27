from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
import os

from langchain_core.messages.tool import tool_call
from langchain_core.tools import tool
from utils.env_loader import require_env

DEEPSEEK_API_KEY = require_env("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

@tool(description="查询天气")
def get_weather()->str:
    return "晴天"

agent=create_agent(
    model=ChatOpenAI(model="deepseek-chat", api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL),
    tools=[get_weather],
    system_prompt="你是一个聊天助手，可以回答用户的问题"
)
res=agent.invoke(
    {
    "messages":[
        {"role":"user","content":"明天北京天气如何"},
    ]
              })
for msg in res["messages"]:
    print(type(msg).__name__,msg.content)
