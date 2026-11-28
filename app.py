# ANSH-HOAT
Hosting bot
import os, zipfile, subprocess, threading, time, shutil
from flask import Flask, request, render_template_string, redirect

app = Flask(__name__)
os.makedirs("bots", exist_ok=True)

process = None
current_bot = "Abhi koi bot nahi hai"
logs = []
start_time = None

HTML = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ANSH HOST</title>
<style>
body{background:#0f0f0f;color:#fff;font-family:sans-serif;padding:15px}
.card{background:#1c1c1c;padding:15px;border-radius:12px;margin:10px 0;border:1px solid #333}
.btn{width:100%;padding:14px;border:none;border-radius:10px;font-weight:bold;margin-top:10px;font-size:16px}
.green{background:#00ff88}.red{background:#ff4444;color:#fff}.blue{background:#0088ff;color:#fff}
input{width:100%;padding:12px;border-radius:8px;border:1px solid #444;background:#222;color:#fff;margin-top:10px;box-sizing:border-box}
.log{background:#000;padding:10px;border-radius:8px;height:200px;overflow:auto;font-size:12px;white-space:pre-wrap}
</style></head><body>
<h2>⚡ ANSH HOST - 24/7 BOT HOSTING</h2>
<div class="card"><b>Status:</b> {{'🟢 LIVE' if running else '🔴 OFF'}}<br><b>Bot:</b> {{bot}}<br><b>Uptime:</b> {{uptime}}</div>
<div class="card"><h3>📤 1. Bot Upload Karo</h3>
<form action="/upload" method="post" enctype="multipart/form-data">
<input type="file" name="file" accept=".py,.zip" required>
<input type="text" name="mainfile" placeholder="Main file naam - jaise main.py (zip ke liye)">
<input type="text" name="token" placeholder="Bot Token (optional)">
<button class="btn blue">UPLOAD KARO</button></form></div>
<div class="card"><h3>🎮 2. Bot Chalao</h3>
<form action="/start" method="post"><button class="btn green">▶️ START BOT</button></form>
<form action="/stop" method="post"><button class="btn red">⏹️ STOP BOT</button></form>
<form action="/restart" method="post"><button class="btn blue">🔄 RESTART</button></form></div>
<div class="card"><h3>📋 Live Logs</h3><div class="log">{{logs}}</div><button class="btn" onclick="location.reload()">Refresh</button></div>
<script>setTimeout(()=>location.reload(),8000)</script>
</body></html>
"""

def read_logs(p):
    global logs
    for line in iter(p.stdout.readline, ''):
        logs.append(line)
        logs = logs[-200:]

@app.route("/")
def home():
    up = "0s"
    if start_time:
        s=int(time.time()-start_time); up=f"{s//3600}h {s%3600//60}m {s%60}s"
    return render_template_string(HTML, running=process is not None and process.poll() is None, bot=current_bot, uptime=up, logs="".join(logs[-40:]))

@app.route("/upload", methods=["POST"])
def upload():
    global current_bot
    f=request.files.get("file")
    if not f: return "No file"
    path=os.path.join("bots", f.filename); f.save(path)
    if f.filename.endswith(".zip"):
        with zipfile.ZipFile(path,'r') as z: z.extractall("bots")
        current_bot=request.form.get("mainfile") or "main.py"
    else:
        current_bot=f.filename
    token=request.form.get("token")
    if token:
        open("bots/.env","w").write(f"BOT_TOKEN={token}")
    logs.append(f"✅ Uploaded: {f.filename} | Main: {current_bot}\n")
    return redirect("/")

@app.route("/start", methods=["POST"])
def start():
    global process, start_time
    if process and process.poll() is None: return redirect("/")
    main=os.path.join("bots", current_bot)
    if not os.path.exists(main):
        logs.append("❌ Pehle file upload karo!\n"); return redirect("/")
    req=os.path.join("bots","requirements.txt")
    if os.path.exists(req): subprocess.run(["pip","install","-r",req])
    process=subprocess.Popen(["python",main],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1,cwd="bots")
    start_time=time.time()
    threading.Thread(target=read_logs,args=(process,),daemon=True).start()
    logs.append(f"🚀 Started: {current_bot}\n")
    return redirect("/")

@app.route("/stop", methods=["POST"])
def stop():
    global process
    if process:
        process.terminate(); process=None; logs.append("⏹️ Stopped\n")
    return redirect("/")

@app.route("/restart", methods=["POST"])
def restart():
    stop(); time.sleep(1); return start()

if __name__=="__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
