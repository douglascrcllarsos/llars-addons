FROM python:3.12-alpine
RUN apk add --no-cache jq
RUN pip install --no-cache-dir aiohttp~=3.9 aiomqtt~=2.0
COPY rootfs/app /app
COPY rootfs/run.sh /run.sh
RUN chmod +x /run.sh
WORKDIR /app
CMD ["/run.sh"]
