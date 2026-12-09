FROM nginx:1.27-alpine
# the web game alone, on a host of its own (fly.toml); the support and download pages are a separate app (fly.site.toml) and never link here
RUN rm -f /usr/share/nginx/html/index.html /usr/share/nginx/html/50x.html
COPY default.conf /etc/nginx/conf.d/default.conf
COPY icon.png /usr/share/nginx/html/
# the game itself sits outside the served folder: reached only at /web, never as a file of its own (MELO 2026-11-29: no /game.html)
COPY web.html /usr/share/nginx/game/web.html
