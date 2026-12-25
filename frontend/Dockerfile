# syntax=docker/dockerfile:1.7

FROM nginxinc/nginx-unprivileged:1.27-alpine

USER 0
RUN apk upgrade --no-cache \
    && addgroup -g 10001 -S appgroup \
    && adduser -u 10001 -S -D -H -G appgroup appuser \
    && mkdir -p /var/cache/nginx /var/run /var/log/nginx /tmp \
    && chown -R 10001:10001 /var/cache/nginx /var/run /var/log/nginx /tmp /etc/nginx/conf.d /usr/share/nginx/html

COPY --chown=10001:10001 nginx.conf /etc/nginx/conf.d/default.conf
COPY --chown=10001:10001 index.html style.css app.js /usr/share/nginx/html/

USER 10001:10001

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/ || exit 1
