import http.server,json,threading,os
DB={}
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=os.environ['SITE'],**k)
    def log_message(s,*a):pass
    def do_GET(s):
        if s.path.startswith('/__db/all'):
            b=json.dumps(DB).encode();s.send_response(200);s.send_header('Content-Type','application/json');s.end_headers();s.wfile.write(b)
        else: super().do_GET()
    def do_POST(s):
        n=int(s.headers.get('Content-Length',0));d=json.loads(s.rfile.read(n) or b'{}')
        if s.path=='/__db/set':DB[d['path']]=d['obj']
        elif s.path=='/__db/del':DB.pop(d['path'],None)
        s.send_response(200);s.end_headers();s.wfile.write(b'ok')
def start(port):
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',port),H);threading.Thread(target=srv.serve_forever,daemon=True).start();return srv
