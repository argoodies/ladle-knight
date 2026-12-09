FROM nginx:1.27-alpine
# ramen-puzzle.fly.dev: the web game only (MELO 2026-12-09); the support and download pages are on ladle-knight.fly.dev (fly.site.toml)
RUN rm -f /usr/share/nginx/html/index.html /usr/share/nginx/html/50x.html
COPY default.conf /etc/nginx/conf.d/default.conf
COPY icon.png 7663a57c94668ec621bbd2abd3736e3d.txt c767ba430051f185a068ec3a9a582c4e.txt /usr/share/nginx/html/
# the game itself sits outside the served folder: reached only at /web, never as a file of its own (MELO 2026-11-29: no /game.html)
COPY web.html /usr/share/nginx/game/web.html
