# Privacy

MVP default behavior stores no user account, shopping history, raw prompt,
conversation ID or raw tool input/result body. Operational telemetry is limited
to aggregate status and latency counters. Evaluation records should use
synthetic test case IDs only.

Public beta requires a reviewed privacy policy and support contact.

`report_result` stores daily worked/failed counts per store and known code
(`code_report_daily`). It stores no reporter identity, IP address or individual
report. Unknown stores and codes are refused, so free text is never stored.
