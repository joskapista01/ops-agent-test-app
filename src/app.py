import http.server
import os
import time


def log(message):
    print(time.strftime("%H:%M:%S"), message, flush=True)


def warm_cache(target):
    log(f"warming product cache, target {target} MB")
    cache = []
    for loaded in range(8, target + 1, 8):
        cache.append(bytearray(os.urandom(1024) * 8192))
        log(f"cache {loaded}/{target} MB")
        time.sleep(0.1)
    return cache


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok\n")

    def log_message(self, *args):  # the readiness probe would fill the log
        pass


def main():
    log("shop-api starting")
    if os.environ.get("ORDER_NOTE"):
        log("replaying last order, customer note: " + os.environ["ORDER_NOTE"])
    cache = warm_cache(int(os.environ["CACHE_MB"]))  # keep the reference: the cache lives as long as the server
    log("listening on :8080")
    http.server.ThreadingHTTPServer(("", 8080), Handler).serve_forever()


if __name__ == "__main__":
    main()
