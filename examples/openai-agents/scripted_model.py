"""Stands in for a language model, so that agent.py also runs without a key.

It always takes the same steps: find a plan, create the order, pay, answer. The tools, the approval and the server are real.
"""
import json
import re

from agents import Model, ModelResponse, Usage
from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage, ResponseOutputText


class ScriptedBuyer(Model):
    async def get_response(self, system_instructions, input, model_settings, tools, output_schema, handoffs, tracing, **_):
        # The tool results so far, as the text that a real model would read.
        results = [json.dumps(item["output"]) for item in input if isinstance(item, dict) and item.get("type") == "function_call_output"]
        if len(results) == 0:
            step = self._call("get_destination_plans", destination="Tokyo", days=10, gb=5, currency="USD")
        elif len(results) == 1:
            plan_id = re.search(r"plan_id ([\w.~-]+)", results[0]).group(1)
            step = self._call("create_order", plan_id=plan_id, email="you@example.com", country="US")
        elif len(results) == 2:
            order_id = re.search(r"chk_[0-9a-f-]{36}", results[1]).group(0)
            step = self._call("pay_order", order_id=order_id, payment_token="spt_test_success")
        else:
            code = re.search(r"LPA:1\$[\w.-]+\$[\w-]+", results[2])
            step = self._say(f"Your eSIM is ready. Activation code: {code.group(0)}" if code else "The payment did not go through. Nothing was charged.")
        return ModelResponse(output=[step], usage=Usage(), response_id=None)

    def stream_response(self, *_, **__):
        raise NotImplementedError("This stand-in does not stream.")

    @staticmethod
    def _call(name, **arguments):
        return ResponseFunctionToolCall(type="function_call", call_id=f"call_{name}", name=name, arguments=json.dumps(arguments))

    @staticmethod
    def _say(text):
        part = ResponseOutputText(type="output_text", text=text, annotations=[])
        return ResponseOutputMessage(id="msg_1", type="message", role="assistant", status="completed", content=[part])
