from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from typing import TypedDict

api_key = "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"
llm = ChatOpenAI(
    model="gpt-4o",
    api_key=api_key
)


class State(TypedDict):
    topic: str
    rounds: int
    arguments: list[str]


def llm_call(role, prompt):
    response = llm.invoke([
        {"role": "system", "content": "You are a Professional debater. " + role},
        {"role": "user", "content": prompt}
    ])
    return response.content


def create_dialog(arg_list):
    str1 = ""
    for arg in arg_list:
        str1 += arg[0]+":"+arg[1]+"\n"
    return str1


def debator_pro(s):
    if s["rounds"] == 0:
        return END
    else:
        argument = llm_call(f"You are supporter of the topic:{s["topic"]} also counter arguments of oponents in 2 line",
                            f"this are previous arguments:{s["arguments"]}")
        args = s["arguments"]
        args.append(argument)
        print("pro::::", args)
        return {"arguments": args, "rounds": s["rounds"] - 1}


def debator_cons(s):
    if s["rounds"] == 0:
        return END
    else:
        argument = llm_call(f"You are opposer of the topic:{s["topic"]} also counter arguments of oponents in 2 line",
                            f"this are previous arguments:{s["arguments"]}")
        args = s["arguments"]
        args.append(argument)
        print("con::::", args)
        return {"arguments": args, "rounds": s["rounds"] - 1}


graph_debate = StateGraph(State)


def route(s):
    if (s["rounds"] == 0):
        return END
    elif (s["rounds"] % 2 == 0):
        return "debator_pro"
    else:
        return "debator_cons"


graph_debate.add_node("debator_pro", debator_pro)
graph_debate.add_node("debator_cons", debator_cons)

graph_debate.add_edge(START, "debator_pro")

graph_debate.add_conditional_edges("debator_pro", route)


app = graph_debate.compile()

result = app.invoke(
    {"topic": "Is AI beneficial for humanity?", "rounds": 4, "arguments": []})
