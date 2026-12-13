#!/bin/sh
# Runs on container start (the official nginx image executes /docker-entrypoint.d/*.sh).
# Writes /config.json from environment variables so ONE image serves every
# environment. Values are JSON-escaped here and re-validated by the browser
# (src/config/runtime.ts only accepts http(s) URLs and well-formed emails).
set -eu

# Keep the nginx file static so nginx variables such as $uri and
# $proxy_add_x_forwarded_for are not accidentally eaten by envsubst. Only
# the upstream hostname is environment-specific.
gateway_upstream="${GATEWAY_UPSTREAM:-gateway:8000}"
case "$gateway_upstream" in
  *[!A-Za-z0-9_.:-]*)
    echo "Invalid GATEWAY_UPSTREAM" >&2
    exit 1
    ;;
esac
sed -i "s|__GATEWAY_UPSTREAM__|${gateway_upstream}|g" /etc/nginx/conf.d/default.conf

escape() {
  # backslash, double quote, then strip control characters
  printf '%s' "${1:-}" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' | tr -d '\000-\037'
}

cat > /usr/share/nginx/html/config.json <<JSON
{
  "environmentLabel": "$(escape "${ICOP_ENVIRONMENT_LABEL:-}")",
  "grafanaUrl": "$(escape "${ICOP_GRAFANA_URL:-}")",
  "apiDocsUrl": "$(escape "${ICOP_API_DOCS_URL:-}")",
  "supportEmail": "$(escape "${ICOP_SUPPORT_EMAIL:-}")"
}
JSON
