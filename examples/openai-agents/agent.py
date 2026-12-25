"""A travel helper built with the OpenAI Agents SDK that buys a test eSIM. Charges nothing.

    pip install "openai-agents>=0.30"
    export OPENAI_API_KEY=...
    python agent.py

    python agent.py --scripted    # the same run without a model and without a key, see scripted_model.py

The SDK stops before every tool in ASK_FIRST and waits for a yes. That is where your user approves the purchase.
"""
import asyncio
import json
import sys

from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp

ASK_FIRST = ["pay_order", "request_refund", "cancel_order"]
TASK = (
    "I just landed in Tokyo and stay for 10 days. Buy me about 5 GB. My email is you@example.com and I live in the US. "
    "This is a test, so pay with the token spt_test_success."
)


async def main():
    async with MCPServerStreamableHttp(
        name="sunsy",
        params={"url": "https://mcp.sunsy.app/buy/mcp"},
        client_session_timeout_seconds=30,
        require_approval={"always": {"tool_names": ASK_FIRST}},
    ) as sunsy:
        settings = {}
        if "--scripted" in sys.argv:
            from scripted_model import ScriptedBuyer

            settings["model"] = ScriptedBuyer()
        agent = Agent(
            name="Travel helper",
            instructions=(
                "You help travelers to get mobile data. Find a plan that covers the whole trip, create the order and tell the user "
                "the plan, the total and the refund rule before you pay. Pay each order once. Give the activation code only to the user."
            ),
            mcp_servers=[sunsy],
            **settings,
        )
        result = await Runner.run(agent, TASK)
        while result.interruptions:
            state = result.to_state()
            for question in result.interruptions:
                print(f"\nThe agent wants to call {question.tool_name} with {json.loads(question.raw_item.arguments)}")
                if input("Allow it? [y/n] ").strip().lower() == "y":
                    state.approve(question)
                else:
                    state.reject(question)
            result = await Runner.run(agent, state)
        print("\n" + str(result.final_output))


asyncio.run(main())
