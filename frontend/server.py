from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import os
BACKEND=os.getenv('BACKEND_URL','http://127.0.0.1:8000')
class Handler(SimpleHTTPRequestHandler):
    def do_api(self):
        length=int(self.headers.get('Content-Length','0')); body=self.rfile.read(length) if length else None
        req=Request(BACKEND+self.path,data=body,method=self.command)
        if self.headers.get('Content-Type'): req.add_header('Content-Type',self.headers['Content-Type'])
        if self.headers.get('Authorization'): req.add_header('Authorization',self.headers['Authorization'])
        try:
            with urlopen(req,timeout=15) as r:
                data=r.read(); self.send_response(r.status)
                for k,v in r.headers.items():
                    if k.lower() not in ('server','date','transfer-encoding','connection'): self.send_header(k,v)
                self.end_headers(); self.wfile.write(data)
        except HTTPError as e:
            data=e.read(); self.send_response(e.code); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(data)
        except URLError:
            self.send_response(503); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(b'{"detail":"Backend unavailable"}')
    def do_GET(self):
        if self.path.startswith('/api/') or self.path.startswith('/uploads/'): return self.do_api()
        return super().do_GET()
    def do_POST(self):
        if self.path.startswith('/api/'): return self.do_api()
        self.send_error(405)
    def do_PATCH(self):
        if self.path.startswith('/api/'): return self.do_api()
        self.send_error(405)
    def do_PUT(self):
        if self.path.startswith('/api/'): return self.do_api()
        self.send_error(405)
PORT=int(os.getenv('PORT','5500'))
ThreadingHTTPServer(('0.0.0.0',PORT),Handler).serve_forever()
