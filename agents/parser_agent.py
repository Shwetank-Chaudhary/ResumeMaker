from agents.common import ollama_llm
from shared import read_prompts, read_guardrails

from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import StateGraph, END, MessagesState, START
from langchain_core.messages import HumanMessage, SystemMessage

from tools import *


class Parser():
    def __init__(self):
        self.prompt = read_prompts("parser_agent_prompt")
        self.gaurdrail = read_guardrails("no_hallucination")
        self.llm = ollama_llm()
        self.tools = [parse_pdf]
        self.llm_with_tools = self.llm.bind_tools(self.tools)

    def assistant(self,state:MessagesState):
        return {"messages": [self.llm_with_tools.invoke(state.get("messages"))]}

    def build_graph(self):
        builder = StateGraph(MessagesState)
        builder.add_node("assistant", self.assistant)
        builder.add_node("tools", ToolNode(self.tools))

        builder.add_edge(START, "assistant")

        builder.add_conditional_edges("assistant",tools_condition)

        builder.add_edge("tools", "assistant")

        graph = builder.compile()

        return graph


async def run_parser(resume_id: str):
    parser = Parser()
    graph = parser.build_graph()
    response = graph.invoke(
        {"messages": [SystemMessage(
            content = parser.prompt 
        ),
        SystemMessage(
            content = f"<Gaurdrails>\n{parser.gaurdrail}\n</Gaurdrails"
        ),
        HumanMessage(
            content = f"""File: docs\\{resume_id}"""
        )
        ]}
    )
    import json
    json_content = json.loads(response["messages"][-1].content)

    return json_content

if __name__ == "__main__":
    parser = Parser()
    graph = parser.build_graph()
    response = graph.invoke(
        {"messages": [SystemMessage(
            content = parser.prompt 
        ),
        SystemMessage(
            content = f"<Gaurdrails>\n{parser.gaurdrail}\n</Gaurdrails"
        ),
        HumanMessage(
            content = f"""File: docs\\Resume-4-10-26.pdf"""
        )
        ]}
    )
    print(response["messages"][-1].content)