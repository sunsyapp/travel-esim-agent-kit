---
name: buy-travel-esim
description: Buy mobile data for a trip. Use this when the user travels abroad and needs internet, a travel eSIM, roaming data or more data for an eSIM from Sunsy. Finds a plan for 200+ destinations, creates the order, pays with Stripe after the user approves the total, returns the activation code, and handles top-ups, setup problems and refunds.
compatibility: Uses the Sunsy MCP server that comes with this plugin. No account and no API key.
---

# Buy a travel eSIM

Sunsy (https://sunsy.app) sells prepaid travel eSIMs with mobile data for 200+ destinations. You can do the whole purchase for your user. The eSIM comes back in the answer to the payment.

## How to reach the shop

Use the tools of the Sunsy MCP server that comes with this plugin (`https://mcp.sunsy.app/buy/mcp`, no sign in). Every step below names its tool. Full guide: https://mcp.sunsy.app/buy

## Before you start

Ask only for what you do not know yet:

1. Destination and dates. For several countries, ask for all of them.
2. Phone model. The phone must support eSIM and must not be locked to a carrier. Check it with `check_device_esim_support`.
3. How the user uses the phone, if they do not know how much data they need. `estimate_data_needed` turns that into gigabytes.
4. Email address for the receipt, and the country where the user lives.

## Buy

1. Call `get_destination_plans` with the destination, the days, the data and the currency. Pick a plan that covers the whole trip in days and in data. For a plan with several countries, check that every country of the trip is in the list.
2. Call `create_order` with `plan_id`, `email` and `country`. It returns the final total and the refund rule. It takes no money. One order holds one eSIM, so create one order for each traveler.
3. **Stop and ask.** Show the user the plan, how long it lasts, the final total and the refund rule. Wait for a clear yes to exactly this total. A request like "find me something" is not a yes.
4. Pay in one of two ways:
   - **In the chat.** Get a Stripe shared payment token for the `network_id`, `amount_minor` and `currency` in the `payment` field of the order, then call `pay_order`. The user approves the payment in their Link wallet. This is open to Link users in the USA and Canada.
   - **On the website.** Give the user `pay_url`. The plan is already selected there. This is a separate purchase, so never pay in both places.
5. When the status is `confirmed`, give the user the order number and the install link for their phone: `install_url_iphone` (iOS 17.4 or later) or `install_url_android`. For any other way to install, use `activation_code`, for example as a QR code.
6. Tell the user: install the eSIM on Wi-Fi, once, on the phone for the trip. At the destination, turn on data roaming for the eSIM.

## Rules

- Never call `pay_order`, or `request_refund` with `confirm: true`, without a clear yes from the user.
- Never pay an order twice. If the status is `processing`, call `get_order` again after a few seconds.
- If the status is `needs_update`, the price or the plan has changed. Nothing was charged. Create a new order and ask again.
- The activation code works like a key: show it only to the buyer, and do not write it to logs or shared files.
- The eSIM has mobile data only. It has no phone number, no calls and no SMS. The user's own SIM keeps working next to it.
- Sunsy does not sell in every country yet. If an order or a payment is refused, nothing was charged. Tell the user that and stop.
- `get_vpn_plans` only shows prices. The VPN cannot be bought with these tools.

## After the purchase

- **Data left, end of the plan:** `get_order`.
- **More data for the same eSIM:** `get_top_ups`, let the user choose, `create_top_up_order`, ask for a yes to the total, `pay_order`. Nothing has to be installed. A top-up is not refunded once it is on the eSIM, unless the eSIM does not work and support cannot fix it.
- **No internet or the eSIM cannot be installed:** `check_esim`. Go through `next_steps` with the user, one at a time. If that does not help, `contact_support` with what you already tried.
- **Invoice:** `get_invoice`. For a company, `set_invoice_company`.
- **Money back:** `request_refund`. The first call only says whether it is possible. A full refund is possible for 30 days if the eSIM was never installed. The eSIM is then canceled for good, so ask before the second call with `confirm: true`.
- **Bought on the website or in the app:** `verify_order` with the order number and the email address, then `confirm_code` with the code that the user got by email.

## Try it without paying

Create an order with any `plan_id` and pay with a test token. It works on the live server, charges nothing, sends no email and creates no real eSIM. Every answer says that it is a test.

| Token | What happens |
| --- | --- |
| `spt_test_success` | The order is confirmed. All other tools work with the same `order_id` |
| `spt_test_declined` | The card is declined and the order stays open |
| `spt_test_bank` | The bank wants a confirmation, so the answer points to `pay_url` |

If the user asks for a test, use a test token and say clearly that no real eSIM was bought.
