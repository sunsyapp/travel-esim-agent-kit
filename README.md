# Travel eSIM agent kit

Your agent lands in Tokyo with its user. The user needs mobile data. With this kit the agent can buy it.

[Sunsy](https://sunsy.app) sells prepaid travel eSIMs for 200+ destinations. An agent can find a plan, create an order and pay with Stripe after the user says yes. The eSIM comes back in the same answer. There is no account and no API key.

This repository has a skill, ready configs for MCP clients and small examples. You can run all of them against a test order that charges nothing.

| | |
| --- | --- |
| MCP server | `https://mcp.sunsy.app/buy/mcp` (Streamable HTTP, no sign in) |
| HTTP API | `https://mcp.sunsy.app/buy/api` ([OpenAPI file](https://mcp.sunsy.app/buy/openapi.json)) |
| HTTP 402 | `POST https://mcp.sunsy.app/buy/api/purchase` ([Machine Payments Protocol](https://mpp.dev), method `stripe`) |
| Full guide | https://mcp.sunsy.app/buy |

## Try it in 30 seconds

You need `curl` and `jq`. The commands use the live server. The test token charges nothing, sends no email and creates no real eSIM.

```bash
API=https://mcp.sunsy.app/buy/api

# Find a plan: Japan, 10 days, about 5 GB
PLAN=$(curl -s "$API/plans?destination=Japan&days=10&gb=5&currency=USD" | jq -r '.plans[0].plan_id')

# Create the order. This takes no money.
ORDER=$(curl -s -X POST $API/orders -H 'content-type: application/json' \
  -d "{\"plan_id\":\"$PLAN\",\"email\":\"you@example.com\",\"country\":\"US\"}" | jq -r .order_id)

# Pay with the test token
curl -s -X POST $API/orders/$ORDER/pay -H 'content-type: application/json' \
  -d '{"payment_token":"spt_test_success"}' | jq '{status, order_number, test, esim}'
```

The answer:

```json
{
  "status": "confirmed",
  "order_number": "TEST ORDER",
  "test": true,
  "esim": {
    "status": "ready_to_install",
    "activation_code": "LPA:1$example.com$TEST-ORDER",
    "sm_dp_address": "example.com",
    "matching_id": "TEST-ORDER"
  }
}
```

A real order has a real activation code there, plus one install link for iPhone and one for Android.

The test order also works with the other tools. Use the same `order_id` to try top-ups, an eSIM check, the invoice, a refund or a message to support.

## How a real purchase works

1. The agent finds a plan that covers the whole trip.
2. `create_order` returns the final total and the refund rule. No money is taken.
3. The agent shows both to the user. The user says yes to exactly this total.
4. The agent pays with a Stripe [shared payment token](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens). With a [Link wallet](https://link.com/agents) the user approves the payment in Link. We never see the card number.
5. The answer has the activation code and the install links. The receipt goes to the user by email.

Paying in the chat with Link is open to Link users in the USA and Canada. Everybody else opens `pay_url`. That is the checkout on sunsy.app with the plan already selected.

Sunsy does not sell in every country yet. If a purchase is not possible, the order or the payment is refused and nothing is charged.

## Connect your agent

### Claude Code

The server alone:

```bash
claude mcp add --transport http sunsy https://mcp.sunsy.app/buy/mcp
```

Or the plugin, which has the server and the skill:

```bash
claude plugin marketplace add sunsyapp/travel-esim-agent-kit
claude plugin install sunsy-travel-esim@sunsy
```

In a session, one line does the same: `/plugin install sunsy-travel-esim --marketplace sunsyapp/travel-esim-agent-kit`

Then ask:

> I am in Tokyo for 10 days and need about 5 GB. Buy a test eSIM and pay with the token spt_test_success. My email is you@example.com and I live in the US. Show me the total before you pay.

### Cursor (now Grok Build)

Put this into `~/.cursor/mcp.json`, or into `.cursor/mcp.json` in your project:

```json
{
  "mcpServers": {
    "sunsy": {
      "url": "https://mcp.sunsy.app/buy/mcp"
    }
  }
}
```

### Kiro

[![Add to Kiro](https://kiro.dev/images/add-to-kiro.svg)](https://kiro.dev/launch/mcp/add?name=sunsy&config=%7B%22url%22%3A%22https%3A%2F%2Fmcp.sunsy.app%2Fbuy%2Fmcp%22%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)

Or put this into `~/.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "sunsy": {
      "url": "https://mcp.sunsy.app/buy/mcp"
    }
  }
}
```

### OpenAI Agents SDK

```python
async with MCPServerStreamableHttp(
    name="sunsy",
    params={"url": "https://mcp.sunsy.app/buy/mcp"},
    require_approval={"always": {"tool_names": ["pay_order", "request_refund", "cancel_order"]}},
) as sunsy:
    agent = Agent(name="Travel helper", mcp_servers=[sunsy])
```

`require_approval` makes the SDK stop before the payment and wait for your user. The full program is [examples/openai-agents/agent.py](examples/openai-agents/agent.py). It also runs without a model and without a key: `python agent.py --scripted`

### Any MCP client

[examples/mcp/test_order.py](examples/mcp/test_order.py) uses the official MCP package for Python and goes through a whole test order in about 40 lines.

### Plain HTTP

[examples/http/test-order.sh](examples/http/test-order.sh) is the purchase from above. [examples/http/after-the-purchase.sh](examples/http/after-the-purchase.sh) shows what can happen around it: a declined card, a bank that wants a confirmation, an eSIM check, a top-up, the invoice and a refund.

### HTTP 402

An agent with a wallet needs only one address. The first request answers with 402 and the exact total. The same request with the payment returns the eSIM.

```bash
link-cli mpp pay https://mcp.sunsy.app/buy/api/purchase \
  --data '{"plan_id":"PLAN_ID","email":"EMAIL","country":"US"}' \
  --context "eSIM for Japan, 5 GB for 30 days, from Sunsy. The user chose this plan in the chat and wants to pay for it now."
```

This is a real purchase with [Stripe's Link command line tool](https://github.com/stripe/link-cli). To see the two requests without a wallet and without a charge, run [examples/http-402/pay.py](examples/http-402/pay.py).

### Other agents that read skills

The skill is in [skills/buy-travel-esim](skills/buy-travel-esim/SKILL.md) and follows the [Agent Skills](https://agentskills.io) format.

```bash
npx skills add sunsyapp/travel-esim-agent-kit
```

## Tools

| Tool | What it does |
| --- | --- |
| `search_destinations`, `get_destination_plans` | Find a country or region and its plans, with live prices and local networks |
| `estimate_data_needed`, `check_device_esim_support`, `get_install_help` | How much data a trip needs, whether a phone supports eSIM, how to install it |
| `create_order` | Creates an order with the final total. Takes no money |
| `pay_order` | Charges the buyer once and returns the eSIM. Ask the user first |
| `get_order`, `cancel_order` | Status, remaining data, end of the plan. Cancel an unpaid order |
| `get_top_ups`, `create_top_up_order` | More data for the same eSIM |
| `check_esim`, `get_help` | Finds out why an eSIM has no internet and what to do next |
| `request_refund` | First call: is a refund possible? Second call with `confirm: true`: do it |
| `get_invoice`, `set_invoice_company`, `resend_receipt` | Invoice and receipt |
| `contact_support`, `get_support_replies` | Write to our team and read the answer |
| `verify_order`, `confirm_code` | Use these tools for an eSIM that was bought on the website or in the app |
| `get_vpn_plans` | Prices of the Sunsy VPN. It is ordered on sunsy.app, not with these tools |

## Test tokens

| Token | What happens |
| --- | --- |
| `spt_test_success` | The order is confirmed with the number `TEST ORDER` |
| `spt_test_declined` | The card is declined. The order stays open |
| `spt_test_bank` | The bank asks for a confirmation. The answer points to `pay_url` |

Every answer to a test order has `test: true` or says that it is a test. Amounts and codes after the test payment are only examples. To test with an order "from somewhere else", call `verify_order` with the number `TEST ORDER` and any email address, then `confirm_code` with `000000`.

You are welcome to use the test order to build and test your own shopping agent, even if you never sell an eSIM. Please stay below 20 requests per second.

## Good habits for an agent that spends money

- Show the plan, the total and the refund rule, and wait for a clear yes.
- Pay each order once. If the status is `processing`, ask again with `get_order` after a few seconds.
- Show the activation code only to the buyer. Whoever has it can install the eSIM.

The server helps with that: one order is never charged twice, the card is only authorized until the eSIM is delivered, and a refund always takes two calls.

## Good to know

- The eSIMs have mobile data only. No phone number, no calls, no SMS. The own SIM keeps working next to the eSIM.
- The phone must support eSIM and must not be locked to a carrier.
- Full refund within 30 days if the eSIM was never installed. Full refund if it does not work and support cannot fix it. [All rules](https://sunsy.app/refunds)
- One order holds one eSIM.

## What this kit sends

The kit has no code that runs in the background. The configs connect your agent to `mcp.sunsy.app`. That server gets what the tools need, for example a destination, and for an order the plan, the email address and the country of the buyer. It does not get your conversation. The example programs call themselves `travel-esim-agent-kit` in their requests, so that we can count how often they run. [Privacy policy](https://sunsy.app/privacy)

## License and contact

The files in this repository are under the [MIT license](LICENSE). The Sunsy name and logo are not part of that license.

We build and run Sunsy, so this is the official kit. Sunsy is a brand of L&L Synergy FlexCo ([imprint](https://sunsy.app/imprint)). Questions about the kit: hello@sunsy.app. Questions about an order: support@sunsy.app or [sunsy.app/help](https://sunsy.app/help).
