"""Public demo only. No live API keys or shared Canva tokens are used."""
import os, threading, time
from collections import deque
from urllib.parse import urlparse
from http.server import ThreadingHTTPServer
import server as app

app.KEY = ''  # Public launch intentionally cannot spend AI credits.
requests = deque()
lock = threading.Lock()
exports = threading.BoundedSemaphore(2)

class PublicHandler(app.Handler):
    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/health':
            return self.js({'ok': True})
        if path == '/api/status':
            return self.js({'configured': False, 'version': '5.1 Public Beta'})
        if path == '/api/canva/status':
            return self.js({'configured': False, 'connected': False, 'preview': False})
        if path.startswith('/api/canva/'):
            return self.js({'error': 'Direct Canva connection is disabled in public beta.'}, 403)
        return super().do_GET()
    def do_POST(self):
        if self.path not in ('/api/generate', '/api/pdf', '/api/pptx'):
            return self.js({'error': 'Not available in public beta.'}, 403)
        # Bound payloads, concurrent work, and total throughput for this demo.
        try:
            if not 0 < int(self.headers.get('Content-Length', '0')) <= 64000:
                return self.js({'error': 'Request is too large.'}, 413)
        except ValueError:
            return self.js({'error': 'Invalid request size.'}, 400)
        with lock:
            now = time.monotonic()
            while requests and now - requests[0] > 60:
                requests.popleft()
            if len(requests) >= 30:
                return self.js({'error': 'The public beta is busy. Try again in a minute.'}, 429)
            requests.append(now)
        if not exports.acquire(blocking=False):
            return self.js({'error': 'The public beta is busy. Try again shortly.'}, 429)
        try:
            return super().do_POST()
        finally:
            exports.release()

class LimitedServer(ThreadingHTTPServer):
    daemon_threads = True
    slots = threading.BoundedSemaphore(16)
    def get_request(self):
        sock, address = super().get_request()
        sock.settimeout(15)
        return sock, address
    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise
    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8765'))
    print(f'StudyFlow public demo listening on port {port}', flush=True)
    LimitedServer(('0.0.0.0', port), PublicHandler).serve_forever()
