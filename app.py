"""A small local web page for the demo video:  python app.py  then open http://localhost:8501
Uses only the Python standard library for the server; the model still runs locally in Ollama."""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
sys.path.insert(0, "assistant")
from rag import Assistant, DEFAULT_MODEL

bot = Assistant()
PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>CurriculumGPT - on-device</title>
<style>body{font-family:Segoe UI,Arial;max-width:860px;margin:30px auto;padding:0 16px;color:#13213a}
h1{margin:0}.tag{display:inline-block;background:#e7f6ec;color:#17733a;border-radius:12px;padding:2px 10px;font-size:13px}
input{width:78%;padding:10px;font-size:16px}button{padding:10px 18px;font-size:16px;background:#2160ff;color:#fff;border:0;border-radius:6px}
.ans{background:#f3f6ff;border-left:4px solid #2160ff;padding:12px;margin-top:18px;font-size:17px}
.src{border:1px solid #dde3f0;border-radius:6px;padding:8px;margin:8px 0;font-size:14px}.meta{color:#667;font-size:13px}</style></head>
<body><h1>CurriculumGPT</h1><p><span class="tag">100% on this laptop - no internet, no cloud API</span>
<span class="meta">Model: MODEL | Document: AICTE Model Curriculum, B.Tech AI &amp; Data Science (157 pages)</span></p>
<input id="q" placeholder="Ask about credits, courses, semesters, grading..." onkeydown="if(event.key=='Enter')go()"><button onclick="go()">Ask</button>
<div id="out"></div><script>
async function go(){const q=document.getElementById('q').value;if(!q)return;const o=document.getElementById('out');o.innerHTML='<p class=meta>Thinking locally...</p>';
const r=await (await fetch('/ask',{method:'POST',body:JSON.stringify({q})})).json();
o.innerHTML='<div class=ans>'+r.answer.replace(/</g,'&lt;')+'</div><p class=meta>Answered in '+r.seconds+' s. Passages used:</p>'+
r.sources.map(s=>'<div class=src><b>Page '+s.page+'</b> <span class=meta>(match score '+s.score+')</span><br>'+s.passage.replace(/</g,'&lt;')+'...</div>').join('');}
</script></body></html>""".replace("MODEL", DEFAULT_MODEL)


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write(PAGE.encode())

    def do_POST(self):
        q = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["q"]
        body = json.dumps(bot.answer(q)).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("CurriculumGPT running at http://localhost:8501  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8501), H).serve_forever()
