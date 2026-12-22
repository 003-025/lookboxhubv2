# HABOUR STORE - v9.3 FINAL - Sorted Boxes + Small Thumbnails
# Run: python habour.py
# Lecturer: 1111 | Student: 2222
# OFFLINE - No Internet

import os
import html
import urllib.parse
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 8000
FILES_DIR = "files"
os.makedirs(FILES_DIR, exist_ok=True)
LECTURER_PIN = "1111"
STUDENT_PIN = "2222"

ALLOWED_VIDEO = (".mp4", ".webm", ".mov", ".mkv")
ALLOWED_IMAGE = (".jpg", ".jpeg", ".png", ".gif", ".webp")
ALLOWED_DOC = (".pdf", ".txt", ".docx", ".pptx")

def shop_page(pin, role, q, upload_box, files_html, count):
    return f"""<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>HABOUR STORE</title>
<style>
body{{font-family:Arial;background:#0f172a;color:white;margin:0;padding:16px}}
.card{{background:#1e293b;border-radius:12px;padding:12px;margin-bottom:10px;display:flex;gap:10px;align-items:center}}
.thumb{{width:80px;height:60px;object-fit:cover;border-radius:8px;flex-shrink:0;background:#334155}}
.section{{background:#0f172a;border:2px solid #334155;border-radius:16px;padding:12px;margin-bottom:14px}}
.section h2{{margin:0 0 10px 0;font-size:17px}}
h1{{color:#facc15;font-size:22px}} a{{color:#38bdf8;text-decoration:none;font-weight:bold}}
input,button{{padding:12px;border-radius:10px;border:none;width:100%;margin-top:8px;font-size:16px}}
button{{background:#facc15;font-weight:bold;color:black}}
.badge{{background:#22c55e;color:black;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold}}
.upload{{background:#312e81}}
.del{{background:#ef4444;color:white;padding:6px 10px;border-radius:8px;text-decoration:none;font-size:12px;display:inline-block;margin-top:6px}}
.read{{background:#22c55e;color:black;padding:6px 10px;border-radius:8px;text-decoration:none;font-size:12px;display:inline-block;margin-top:6px;font-weight:bold}}
video{{width:100%;border-radius:12px;background:black}}
</style></head><body>
<h1>HABOUR STORE</h1>
<p>OFFLINE - Read without data. No internet needed.</p>
<p>Role: <span class="badge">{role}</span> | PIN: {pin}</p>
<form method="GET" action="/">
<input type="hidden" name="pin" value="{pin}">
<input type="text" name="q" placeholder="Search notes... e.g Biology" value="{q}">
<button>Search</button>
</form>
{upload_box}
<h2>Files in Store ({count})</h2>
{files_html}
<p style="opacity:0.6;font-size:12px">PHRENVITECHOLOGY TECH MODULES - HABOUR STORE - Offline, Lecturer uploads once, students read free.</p>
</body></html>"""

class StoreHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        pin = qs.get("pin", [""])[0]
        q = qs.get("q", [""])[0].lower()

        if pin not in [LECTURER_PIN, STUDENT_PIN] and not parsed.path.startswith("/files/") and not parsed.path.startswith("/view/"):
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            login_page = """
            <body style="font-family:Arial;background:#0f172a;color:white;padding:20px;text-align:center">
            <h1>HABOUR STORE</h1><p>Enter PIN to enter store</p>
            <form method="GET" action="/"><input name="pin" placeholder="PIN: 1111 or 2222" style="padding:14px;font-size:18px;border-radius:10px;width:80%;text-align:center">
            <br><br><button style="padding:14px 30px;background:#facc15;border:none;border-radius:10px;font-weight:bold;font-size:16px">Enter Store</button></form>
            <p style="opacity:0.6">Lecturer: 1111 - Student: 2222</p></body>
            """
            self.wfile.write(login_page.encode())
            return

        if parsed.path.startswith("/delete/"):
            if pin != LECTURER_PIN:
                self.send_response(403); self.end_headers(); self.wfile.write(b"Only lecturer can delete"); return
            fname = urllib.parse.unquote(parsed.path[len("/delete/"):].split("?")[0])
            fpath = os.path.join(FILES_DIR, fname)
            if os.path.exists(fpath):
                try: os.remove(fpath)
                except Exception as e: print("Delete error:", e)
            self.send_response(303)
            self.send_header("Location", f"/?pin={pin}")
            self.end_headers()
            return

        if parsed.path.startswith("/view/"):
            fname = urllib.parse.unquote(parsed.path[len("/view/"):].split("?")[0])
            safe = urllib.parse.quote(fname)
            lower = fname.lower()
            if lower.endswith(ALLOWED_VIDEO):
                view_page = f"""
                <body style="font-family:Arial;background:#0f172a;color:white;margin:0;padding:12px;text-align:center">
                <a href="/?pin={pin}" style="color:#facc15;font-weight:bold;text-decoration:none">Back to Store</a>
                <h3>{html.escape(fname)}</h3>
                <p style="font-size:12px;opacity:0.8">WATCH ONLY - Video plays here, NOT downloaded</p>
                <video controls playsinline controlsList="nodownload" src="/files/{safe}?pin={pin}" style="width:100%;max-height:75vh;border-radius:12px;background:black"></video>
                </body>
                """
            elif lower.endswith(ALLOWED_IMAGE):
                view_page = f"""
                <body style="font-family:Arial;background:#0f172a;color:white;margin:0;padding:12px;text-align:center">
                <a href="/?pin={pin}" style="color:#facc15;font-weight:bold;text-decoration:none">Back to Store</a>
                <h3>{html.escape(fname)}</h3>
                <p style="font-size:12px;opacity:0.8">VIEW ONLY - Photo shows here, NOT downloaded</p>
                <img src="/files/{safe}?pin={pin}" style="width:100%;border-radius:12px;background:white">
                </body>
                """
            else:
                view_page = f"""
                <!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
                <style>body{{font-family:Arial;background:#0f172a;color:white;margin:0;padding:12px}} a{{color:#facc15;text-decoration:none;font-weight:bold}} .btn{{display:block;background:#facc15;color:black;padding:18px;border-radius:12px;font-weight:bold;font-size:18px;text-decoration:none;text-align:center;margin:16px 0}}</style>
                </head><body>
                <a href="/?pin={pin}">Back to Store</a>
                <h3>{html.escape(fname)}</h3>
                <p style="font-size:13px;opacity:0.8">OFFLINE VIEW - No Internet Needed<br>Tap below, book opens in your phone reader.</p>
                <a class="btn" href="/files/{safe}?pin={pin}">READ NOW - Open Book</a>
                <p style="font-size:12px;opacity:0.7">After reading, press Back in your phone to return to HABOUR STORE.<br>Do NOT press Save / Download inside the reader if you don't want it saved.</p>
                </body></html>
                """
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(view_page.encode())
            return

        if parsed.path == "/" or parsed.path.startswith("/?"):
            role = "LECTURER (Can Upload)" if pin == LECTURER_PIN else "STUDENT (View Only)"
            files = os.listdir(FILES_DIR)
            if q:
                files = [f for f in files if q in f.lower()]
            files = sorted(files)
            videos = [f for f in files if f.lower().endswith(ALLOWED_VIDEO)]
            photos = [f for f in files if f.lower().endswith(ALLOWED_IMAGE)]
            docs = [f for f in files if f.lower().endswith(ALLOWED_DOC)]
            others = [f for f in files if f not in videos + photos + docs]

            def make_card(f):
                safe = urllib.parse.quote(f)
                lower = f.lower()
                delete_btn = ""
                if pin == LECTURER_PIN:
                    delete_btn = f'<br><a class="del" href="/delete/{safe}?pin={pin}" onclick="return confirm(\'Delete {html.escape(f)} ?\')">DELETE</a>'
                if lower.endswith(ALLOWED_VIDEO):
                    return f'<div class="card"><div style="width:80px;height:60px;background:#000;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:28px;flex-shrink:0">🎬</div><div style="flex:1"><b>{html.escape(f)}</b><br><a class="read" href="/view/{safe}?pin={pin}">WATCH NOW</a>{delete_btn}</div></div>'
                elif lower.endswith(ALLOWED_IMAGE):
                    return f'<div class="card"><img class="thumb" src="/files/{safe}?pin={pin}"><div style="flex:1"><b>🖼️ {html.escape(f)}</b><br><a class="read" href="/view/{safe}?pin={pin}">VIEW PHOTO</a>{delete_btn}</div></div>'
                else:
                    return f'<div class="card"><div style="width:80px;height:60px;background:#334155;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:28px;flex-shrink:0">📄</div><div style="flex:1"><b>{html.escape(f)}</b><br><a class="read" href="/view/{safe}?pin={pin}">READ NOW</a>{delete_btn}</div></div>'

            files_html = ""
            if videos:
                files_html += f'<div class="section"><h2>🎬 VIDEOS ({len(videos)})</h2>' + "".join([make_card(f) for f in videos]) + '</div>'
            if photos:
                files_html += f'<div class="section"><h2>🖼️ PHOTOS ({len(photos)})</h2>' + "".join([make_card(f) for f in photos]) + '</div>'
            if docs:
                files_html += f'<div class="section"><h2>📄 DOCUMENTS ({len(docs)})</h2>' + "".join([make_card(f) for f in docs]) + '</div>'
            if others:
                files_html += f'<div class="section"><h2>📁 OTHER ({len(others)})</h2>' + "".join([make_card(f) for f in others]) + '</div>'
            if not files_html:
                files_html = "<p>No files yet. Lecturer, upload one.</p>"
            upload_box = ""
            if pin == LECTURER_PIN:
                upload_box = f'''
                <div class="card upload"><h3>Lecturer Upload - Select MANY files</h3>
                <form method="POST" action="/upload?pin={pin}" enctype="multipart/form-data">
                <input type="file" name="file" multiple accept="video/*,image/*,.pdf,.docx,.pptx,.txt" required style="background:white;color:black">
                <p style="font-size:12px;opacity:0.8">Videos, Photos, PDFs - Hold Ctrl (PC) or Select Multiple (Phone)</p>
                <button>Upload All Selected Files</button></form></div>'''
            page = shop_page(pin, role, html.escape(q), upload_box, files_html, len(files))
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(page.encode())
            return

        if parsed.path.startswith("/files/"):
            fname = urllib.parse.unquote(parsed.path[len("/files/"):].split("?")[0])
            fpath = os.path.join(FILES_DIR, fname)
            if os.path.exists(fpath):
                size = os.path.getsize(fpath)
                range_header = self.headers.get("Range")
                if range_header and fname.lower().endswith(ALLOWED_VIDEO):
                    try: start = int(range_header.replace("bytes=", "").split("-")[0] or 0)
                    except: start = 0
                    end = size - 1
                    length = size - start
                    self.send_response(206)
                    self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Length", str(length))
                else:
                    start = 0
                    length = size
                    self.send_response(200)
                    self.send_header("Content-Length", str(length))
                    self.send_header("Accept-Ranges", "bytes")
                if fname.lower().endswith(".pdf"):
                    self.send_header("Content-type", "application/pdf")
                elif fname.lower().endswith(".mp4"):
                    self.send_header("Content-type", "video/mp4")
                elif fname.lower().endswith(".webm"):
                    self.send_header("Content-type", "video/webm")
                elif fname.lower().endswith(".png"):
                    self.send_header("Content-type", "image/png")
                elif fname.lower().endswith((".jpg", ".jpeg")):
                    self.send_header("Content-type", "image/jpeg")
                elif fname.lower().endswith(".gif"):
                    self.send_header("Content-type", "image/gif")
                elif fname.lower().endswith(".webp"):
                    self.send_header("Content-type", "image/webp")
                else:
                    self.send_header("Content-type", "application/octet-stream")
                self.send_header("Content-Disposition", "inline")
                self.end_headers()
                with open(fpath, "rb") as fh:
                    fh.seek(start)
                    self.wfile.write(fh.read())
                return
        self.send_response(404)
        self.end_headers()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        pin = qs.get("pin", [""])[0]
        if pin != LECTURER_PIN:
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"Only lecturer can upload")
            return
        if parsed.path.startswith("/upload"):
            length = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(length)
            content_type = self.headers.get('Content-Type', '')
            try:
                m = re.search(r'boundary=(.+)', content_type)
                if m:
                    boundary = m.group(1).strip().strip('"').encode()
                    parts = data.split(b'--' + boundary)
                    saved = 0
                    for part in parts:
                        if b'filename="' not in part:
                            continue
                        fm = re.search(rb'filename="([^"]+)"', part)
                        if not fm:
                            continue
                        filename = fm.group(1).decode(errors='ignore')
                        if not filename:
                            continue
                        if b'\r\n\r\n' not in part:
                            continue
                        body = part.split(b'\r\n\r\n', 1)[1]
                        if body.endswith(b'\r\n'):
                            body = body[:-2]
                        safe_name = os.path.basename(filename)
                        with open(os.path.join(FILES_DIR, safe_name), "wb") as out:
                            out.write(body)
                        saved += 1
                    print(f"Uploaded {saved} files")
            except Exception as e:
                print("Upload error:", e)
            self.send_response(303)
            self.send_header("Location", f"/?pin={pin}")
            self.end_headers()

print(f"HABOUR STORE running on http://0.0.0.0:{PORT}")
print(f"Lecturer PIN: {LECTURER_PIN} | Student PIN: {STUDENT_PIN}")
ThreadingHTTPServer(("0.0.0.0", PORT), StoreHandler).serve_forever()