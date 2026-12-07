FROM nginx:1.27-alpine
# the base image ships its own welcome page; there is to be nothing at the root
RUN rm -f /usr/share/nginx/html/index.html /usr/share/nginx/html/50x.html
COPY default.conf /etc/nginx/conf.d/default.conf
COPY android.html ios.html privacy.html support.html icon.png testflight.png 7663a57c94668ec621bbd2abd3736e3d.txt c767ba430051f185a068ec3a9a582c4e.txt ladle-knight.apk /usr/share/nginx/html/
# the game itself sits outside the served folder: reached only at /web, never as a file of its own (MELO 2026-11-29: no /game.html)
COPY web.html /usr/share/nginx/game/web.html
