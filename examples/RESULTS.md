# Last run of the examples

December 26, 2026, 00:05 (Vienna), against the live server with test tokens. Nothing was charged.

| Example | Version | Result |
| --- | --- | --- |
| Quick start in the [README](../README.md) | bash, zsh | `confirmed`, `TEST ORDER`. The answer is exactly the one in the README |
| [http/test-order.sh](http/test-order.sh) | sh, bash, dash | Order with total $8.49, then `confirmed`. Takes about half a second |
| [http/after-the-purchase.sh](http/after-the-purchase.sh) | sh, dash | All seven steps: declined, `pay_on_website`, `confirmed`, `never_installed`, two top-ups, test invoice, refund `possible` and `refunded` |
| [http-402/pay.py](http-402/pay.py) | Python 3.9 | `402 Payment Required` with 849 usd, then `200 confirmed` and a receipt |
| [mcp/test_order.py](mcp/test_order.py) | Python 3.12, mcp 2.4.1 | 22 tools, `confirmed`, activation code of the test order |
| [openai-agents/agent.py](openai-agents/agent.py) `--scripted` | Python 3.12, openai-agents 0.30.0 | Stops before `pay_order`. With yes: `confirmed`. With no: no payment |
| `claude mcp add` from the README | Claude Code 2.1.358 | `Connected` |
| The plugin in this repository | Claude Code 2.1.358 | `claude plugin validate --strict` passes. Added as a marketplace and installed from a local copy: 1 skill, 1 MCP server |
| The skill in this repository | skills 1.12.2 | Found as `buy-travel-esim` |
| `link-cli mpp decode` with our 402 challenge | link-cli 1.7.1 | Reads amount, currency and network ID |

Not run yet:

- `agent.py` with a live OpenAI model. The run above used the stand-in from `scripted_model.py`.
- A whole conversation in Claude Code. The connection and the installation were checked.
- Cursor and Gemini CLI. Their configs follow the documented format, but we did not start the apps.
- `link-cli mpp pay` with a real Link wallet.
- The install commands that load this repository from GitHub.
