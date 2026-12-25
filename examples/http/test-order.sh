#!/bin/sh
# Buys a test eSIM for Japan with plain HTTP. Charges nothing, sends no email, creates no real eSIM.
# Needs curl and jq. Usage: sh test-order.sh
set -eu
API=https://mcp.sunsy.app/buy/api
http() { curl -sf -A travel-esim-agent-kit -H 'content-type: application/json' "$@"; }

# 1. Find a plan: Japan, 10 days, about 5 GB.
PLAN=$(http "$API/plans?destination=Japan&days=10&gb=5&currency=USD" | jq -r '.plans[0].plan_id')

# 2. Create the order. This returns the final total and takes no money.
ORDER=$(http -X POST "$API/orders" -d "{\"plan_id\":\"$PLAN\",\"email\":\"you@example.com\",\"country\":\"US\"}")
printf '%s' "$ORDER" | jq '{status, plan: .plan.title, total: .total.display, refund: .terms.refund}'
ORDER_ID=$(printf '%s' "$ORDER" | jq -r .order_id)

# 3. In a real purchase the user approves this total now. Here a test token pays.
http -X POST "$API/orders/$ORDER_ID/pay" -d '{"payment_token":"spt_test_success"}' | jq '{status, order_number, test, esim}'
