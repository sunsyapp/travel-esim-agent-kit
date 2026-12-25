# Sunsy travel eSIM plugin

This plugin lets Claude find, buy and manage a travel eSIM for a trip. It adds the Sunsy MCP server (`https://mcp.sunsy.app/buy/mcp`) and the skill `buy-travel-esim`.

## What you can ask

- "I am in Tokyo for 10 days and need about 5 GB. Buy me an eSIM, but show me the total first."
- "How much data do I have left on this order?"
- "My eSIM has no internet. What should I do?"

## Setup

There is no account and no key. Install the plugin and ask your question. Claude shows the final total before anything is paid, and nothing is paid without your approval. You approve a payment in the chat with a Link wallet (USA and Canada). Everybody else gets a payment page on sunsy.app.

## Data

- **Sunsy (`mcp.sunsy.app`)** gets the plan, the email address for the receipt and the country of the buyer, and only for an order. We keep paid orders for support, refunds and invoices. We never receive the conversation.
- **Link by Stripe** handles the approval and the payment. The card number never reaches Claude or Sunsy.

## Test without paying

Pay an order with the token `spt_test_success`. Nothing is charged, no email is sent and no real eSIM is created.

## More

- Guide and examples: https://github.com/sunsyapp/travel-esim-agent-kit
- Tool reference: https://mcp.sunsy.app/buy
- Privacy: https://sunsy.app/privacy
- Help: support@sunsy.app
