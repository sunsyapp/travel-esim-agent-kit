#!/bin/sh
# What can happen around a purchase, on test orders: declined card, bank confirmation, eSIM check, top-up, invoice, refund.
# Charges nothing, sends no email. Needs curl and jq. Usage: sh after-the-purchase.sh
set -eu
API=https://mcp.sunsy.app/buy/api
get() { curl -sf -A travel-esim-agent-kit "$API/$1"; }
post() { curl -sf -A travel-esim-agent-kit -X POST "$API/$1" -H 'content-type: application/json' -d "$2"; }

PLAN=$(get 'plans?destination=Japan&days=10&gb=5&currency=USD' | jq -r '.plans[0].plan_id')
new_order() { post orders "{\"plan_id\":\"$PLAN\",\"email\":\"you@example.com\",\"country\":\"US\"}" | jq -r .order_id; }

echo '1. The card is declined. The order stays open.'
post "orders/$(new_order)/pay" '{"payment_token":"spt_test_declined"}' | jq -c '{status, message: .messages[1]}'

echo '2. The bank wants a confirmation. The user finishes on the website.'
post "orders/$(new_order)/pay" '{"payment_token":"spt_test_bank"}' | jq -c '{status, message: .messages[1]}'

echo '3. The payment works.'
ID=$(new_order)
post "orders/$ID/pay" '{"payment_token":"spt_test_success"}' | jq -c '{status, order_number}'

echo '4. The eSIM has no internet: what is wrong?'
get "orders/$ID/check" | jq -c '{finding, first_step: .next_steps[0]}'

echo '5. More data for the same eSIM.'
get "orders/$ID/top-ups" | jq -c '.top_ups[] | {title, price: .price.display}'

echo '6. The invoice.'
get "orders/$ID/invoice" | jq -c '{invoice_number, pdf_url}'

echo '7. A refund. The first call only asks, the second one with confirm does it.'
post "orders/$ID/refund" '{}' | jq -c '{status, test}'
post "orders/$ID/refund" '{"confirm":true}' | jq -c '{status, test}'
