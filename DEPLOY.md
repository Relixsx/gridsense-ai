# Truehost cPanel • isolated deployment

Use GridSense_cPanel.zip. No changes to the portfolio root or AgentEval Nexus are required. The account quota, Passenger configuration, DNS permissions and TLS state must be verified from inside cPanel.

1. In Domains create grid.relixsx.com with its own document root. Disable document-root sharing. Check DNS and run AutoSSL if needed. Leave the portfolio and agents subdomain unchanged.
2. Check Resource Usage and available file space. In Setup Python App choose 3.11.18 if offered, root gridsense-ai outside public_html, URL grid.relixsx.com at /, startup passenger_wsgi.py and callable application. Create the new app. If cPanel adds a placeholder startup file, keep a backup of that new placeholder outside the app.
3. In File Manager upload and extract the ZIP directly under the new application root. passenger_wsgi.py, requirements-cpanel.txt and dist must be siblings. Keep only dist public if configuring static routing. Remove the uploaded ZIP. No pip installation, secrets or database are needed. Restart this app only.
4. Verify https://grid.relixsx.com/health reports ready and version gs-1. Check the chart and Largest trend error case. The measured outcome should be 12.60 °C. Verify both downloads on Research. Inspect Python logs if a route fails. Check that requests for /passenger_wsgi.py and /.env return 404. Do not publish the Python files as static text.
5. If Python hosting is unavailable, put only the contents of dist in the isolated subdomain document root. The browser replay works without an API. The two backend routes are then absent. Roll back by detaching only the new app and restoring its previous files if any.

## API for future integrations

GET /health for liveness. GET /model.json for input bounds and model identity. GET /readings.json for historical evidence. GET /results.json and /followup.json for aggregate uncertainty and robustness. POST /api/v1/forecast accepts one JSON object with hour (integer 0–23 as recorded), optional model and history of exactly seven consecutive hourly triples in chronological order ending at that hour. The example is synthetic.

```bash
curl -sS https://grid.relixsx.com/api/v1/forecast -H 'Content-Type: application/json' \
 -d '{"hour":9,"model":"Trend ridge","history":[[20,5,34],[20,5,34],[20,5,34],[20,5,34],[20,5,34],[20,5,34],[20,5,34]]}'
```

Each triple is oil °C, ambient °C and current A. Responses contain abstain, version, model, horizon_h, oil_c, forecast_c, interval_c and change_terms_c. If abstain is true the response contains only the flag and reason (missing or range). Do not impute silently. Compare the later measured value with the interval for a review flag. No causal diagnosis follows. Invalid input yields 400, unsupported method 405, size 413, media 415 and local quota 429. Static deployment offers the same forecast arithmetic through engine.js with browser JSON export, without POST or /health.
