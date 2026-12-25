"""Buys a test eSIM over MCP. Charges nothing, sends no email, creates no real eSIM.

    pip install "mcp>=2"
    python test_order.py
"""
import asyncio

from mcp import Client
from mcp_types import Implementation

SERVER = "https://mcp.sunsy.app/buy/mcp"


async def main():
    async with Client(SERVER, client_info=Implementation(name="travel-esim-agent-kit", version="1.0.0")) as sunsy:
        tools = await sunsy.list_tools()
        print(len(tools.tools), "tools")

        async def call(name, **arguments):
            result = await sunsy.call_tool(name, arguments)
            if result.is_error:
                raise RuntimeError(result.content[0].text)
            return result.structured_content

        plans = await call("get_destination_plans", destination="Tokyo", days=10, gb=5, currency="USD")
        plan = plans["plans"][0]
        print("Plan:", plans["destination"]["name"], plan["title"], plan["price"]["display"])

        order = await call("create_order", plan_id=plan["plan_id"], email="you@example.com", country="US")
        print("Total:", order["total"]["display"], "|", order["terms"]["refund"])

        # Ask your user here. pay_order charges the buyer, so it needs a yes to exactly this total.
        paid = await call("pay_order", order_id=order["order_id"], payment_token="spt_test_success")
        print("Status:", paid["status"], "| test order:", paid["test"])
        print("Activation code:", paid["esim"]["activation_code"])


asyncio.run(main())
