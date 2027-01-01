# Privacy

The hosted service is covered by the
[BuyLo privacy policy](https://www.getbuylo.com/privacy). `/privacy` on the
server redirects there.

This page describes what the code in this repository stores.

## Analytics

When `ANALYTICS_ENABLED` is true (the default), each `find_coupons` call adds rows
to `coupon_query_event` and `coupon_query_merchant` in the server's own database:

- time, status, data mode and snapshot ID
- the requested store text, with unusual characters removed and cut to 253
  characters, plus the matched store name and domain
- product category and country, if provided
- match reason and offer counts
- lookup duration and redacted exception type for failed calls

It does not store prompts, IP addresses, user or conversation IDs, coupon codes,
offer descriptions or full tool results. The requested store is saved as the
assistant sent it, so it can contain whatever text the assistant put there.

When an assistant calls `report_result`, the server only accepts a known code for
a covered merchant and increments daily aggregate worked/failed counts in
`coupon_report_daily`. It stores the merchant, normalized code key, date and
aggregate counts. It does not store reporter identity, prompts, order details,
prices, carts or free-form feedback, and reports do not affect ranking yet.

The code does not delete analytics rows automatically.

Operators can read aggregate analytics with `savings analytics` or the protected
`/ops/analytics` endpoint when `OPS_TOKEN` is configured.

## Logs

The web server's access log includes the connecting IP address, request path and
status. It does not include tool arguments. The hosting provider may keep its own
request logs.
