from langchain.agents import create_agent, AgentState
from langchain.agents.middleware import before_agent, after_agent, before_model, after_model, wrap_model_call, \
    wrap_tool_call
from langchain_openai import ChatOpenAI
import os

from langchain_core.messages.tool import tool_call
from langchain_core.tools import tool
from langgraph.runtime import Runtime
from utils.env_loader import require_env

DEEPSEEK_API_KEY = require_env("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

@tool(description="查询天气")
def get_weather(city)->str:
    return f"{city}:晴天"
@before_agent
def log_before_agent(state:AgentState,runtime:Runtime)->None:
    print(f"[before agent]agent启动，并附带{len(state['messages'])}消息")

@after_agent
def log_after_agent(state: AgentState, runtime: Runtime) -> None:
        print(f"[after agent]agent结束，并附带{len(state['messages'])}消息")
@before_model
def log_before_model(state: AgentState, runtime: Runtime) -> None:
        print(f"[before model]模型即将调用，并附带{len(state['messages'])}消息")

@after_model
def log_after_model(state: AgentState, runtime: Runtime) -> None:
        print(f"[after model]模型即将调用，并附带{len(state['messages'])}消息")

@wrap_model_call
def model_call_hook(request,handler):
    print("模型调用啦")
    return handler(request)
@wrap_tool_call
def monitor_tool(request,handler):
    print(f"工具执行：{request.tool_call['name']}")
    print(f"工具传入参数：{request.tool_call['args']}")
    return handler(request)
agent=create_agent(
    model=ChatOpenAI(model="deepseek-chat", api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL),
    tools=[get_weather],
    middleware=[log_before_agent,log_after_agent,log_before_model,log_after_model, model_call_hook,monitor_tool]
)
res=agent.invoke(
    {
    "messages":[
        {"role":"user","content":"明天北京天气如何"}
    ]
              })
print(res)

