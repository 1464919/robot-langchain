from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage

from model.factory import chat_model
from utils.prompt_loader import load_system_prompts
from agent.tools.agent_tools import rag_summarize,get_weather,get_user_location,get_user_id, get_current_month,fetch_external_data,get_city_info
from agent.tools.middleware import monitor_tool, log_before_model, report_prompt_switch, fill_context_for_report


class ReactAgent:
    def __init__(self):
        self.agent=create_agent(
            model=chat_model,
            system_prompt=load_system_prompts(),
            tools=[rag_summarize,get_weather,get_user_location,get_user_id, get_current_month,fetch_external_data,get_city_info,fill_context_for_report ],
            middleware=[monitor_tool,log_before_model,report_prompt_switch]
        )

    def excute_stream(self, query: str):
        input_dict = {
            "messages": [
                {"role": "user", "content": query}
            ]
        }
        seen_count = 1
        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):
            messages = chunk["messages"]
            for msg in messages[seen_count:]:
                if isinstance(msg, AIMessage):
                    if msg.tool_calls:
                        for tc in msg.tool_calls:
                            yield {"type": "tool_call", "tool": tc["name"], "args": tc["args"]}
                    if msg.content:
                        yield {"type": "text", "content": msg.content.strip()}
                elif isinstance(msg, ToolMessage):
                    yield {
                        "type": "tool_result",
                        "tool": msg.name,
                        "result": str(msg.content)[:1000]
                    }
            seen_count = len(messages)


if __name__ == '__main__':
    agent = ReactAgent()
    for chunk in agent.excute_stream("扫地机器人在我所在地区如何保养维修"):
        print(chunk)
