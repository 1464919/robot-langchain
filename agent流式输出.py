from langchain_core.messages.tool import tool_call
from langchain_core.tools import tool
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
import os
from utils.env_loader import require_env

DEEPSEEK_API_KEY = require_env("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
@tool(description="获取股票价格，传入股票名称，返回字符串信息")
def get_price(name)->str:
    return f"股票{name}的价格是20元"
@tool(description="获取股票信息，传入股票名称，返回字符串信息")
def get_info(name)->str:
    return f"股票{name}是一家A股上市公司"

agent=create_agent(
    model=ChatOpenAI(model="deepseek-chat", api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL),
    tools=[get_price,get_info],
    system_prompt="你是一个聊天助手，可以回答用户的问题"
)
for chunk in agent.stream(
    {
    "messages":[
        {"role":"user","content":"阿里股价多少，并介绍一下"},
    ]
              },stream_mode="values"):

    latest_messages=chunk["messages"][-1]

    if latest_messages:
         print(type(latest_messages).__name__,latest_messages.content)
    try:
        if latest_messages.tool_calls:
             print(f"工具调用:{[tc['name']for tc in latest_messages.tool_calls]}")
    except AttributeError as e:
        pass
