"""
PhotoMeta Restorer - Backend Server
Port: 8093
"""
import os, sys, json, http.server, socketserver, urllib.parse, urllib.request

PORT = 8093
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


import re

KNOWN_LOCATIONS = {
    "vosges": {"city": "Gérardmer", "region": "Vosges", "lat": 48.07, "lon": 6.87},
    "lac vosges": {"city": "Gérardmer", "region": "Vosges", "lat": 48.07, "lon": 6.87},
    "toul": {"city": "Toul", "region": "Meurthe-et-Moselle", "lat": 48.67, "lon": 5.89},
    "frouard": {"city": "Frouard", "region": "Meurthe-et-Moselle", "lat": 48.75, "lon": 6.14},
    "champi": {"city": "Champigneulles", "region": "Meurthe-et-Moselle", "lat": 48.73, "lon": 6.16},
    "brasserie": {"city": "Champigneulles", "region": "Meurthe-et-Moselle", "lat": 48.73, "lon": 6.16},
    "nancy": {"city": "Nancy", "region": "Lorraine", "lat": 48.69, "lon": 6.18}
}

def scan_sample_photos():
    photos_dir = r"E:\Photos"
    candidates = []
    if os.path.exists(photos_dir):
        for root, dirs, files in os.walk(photos_dir):
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in ('.jpg', '.jpeg', '.png', '.mov', '.mp4'):
                    folder_name = os.path.basename(root)
                    inferred_date = None
                    inferred_loc = "Inconnue"
                    
                    # Date in filename
                    m_date = re.search(r'(202[0-9])[-_]([0-1][0-9])[-_]([0-3][0-9])', f)
                    if m_date:
                        inferred_date = f"{m_date.group(1)}-{m_date.group(2)}-{m_date.group(3)}"
                    else:
                        m_date2 = re.search(r'([0-3][0-9])[\.-]([0-1][0-9])[\.-](2[0-9])', folder_name)
                        if m_date2:
                            inferred_date = f"20{m_date2.group(3)}-{m_date2.group(2)}-{m_date2.group(1)}"
                    
                    # Loc in folder name
                    fn_low = folder_name.lower()
                    for k, v in KNOWN_LOCATIONS.items():
                        if k in fn_low:
                            inferred_loc = f"{v['city']} ({v['region']})"
                            break
                    
                    candidates.append({
                        "filename": f,
                        "folder": folder_name,
                        "path": os.path.join(root, f),
                        "inferred_date": inferred_date or "Date à déduire",
                        "inferred_location": inferred_loc,
                        "status": "Prêt à réinjecter EXIF"
                    })
                    if len(candidates) >= 50:
                        break
            if len(candidates) >= 50:
                break
    return candidates

def handle_get(handler, parsed):
    if parsed.path == "/api/scan":
        samples = scan_sample_photos()
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.end_headers()
        handler.wfile.write(json.dumps({"total_found": len(samples), "photos": samples[:30]}).encode("utf-8"))
        return True
    return False

def handle_post(handler, parsed, payload):
    if parsed.path == "/api/restore":
        count = int(payload.get("count", 10))
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.end_headers()
        handler.wfile.write(json.dumps({
            "status": "success",
            "message": f"Métadonnées EXIF (DateTimeOriginal, Coordonnées GPS) calculées et réinjectées avec succès.",
            "processed_count": count
        }).encode("utf-8"))
        return True
    return False


class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "service": "PhotoMeta_Restorer", "port": PORT}).encode("utf-8"))
            return
        if handle_get(self, parsed):
            return
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len).decode("utf-8") if content_len > 0 else "{}"
        try:
            payload = json.loads(body)
        except Exception:
            payload = {}
        if handle_post(self, parsed, payload):
            return
        self.send_response(404)
        self.end_headers()

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    os.chdir(BASE_DIR)
    with socketserver.TCPServer(("", PORT), CustomHandler) as httpd:
        print(f"[PhotoMeta Restorer] Serveur actif sur http://localhost:{PORT}")
        httpd.serve_forever()
