import http.server
import socketserver
import sqlite3
import webbrowser
from urllib.parse import urlparse

PORT = 3000
DB_NAME = "tree_data.db"

# Создаем базу данных при запуске
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS saves (id INTEGER PRIMARY KEY, data TEXT)")
    conn.commit()
    conn.close()

# Логика нашего сервера
class SkillTreeServer(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        # Если интерфейс просит загрузить данные
        if parsed_path.path == '/load':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("SELECT data FROM saves WHERE id = 1")
            row = c.fetchone()
            conn.close()
            
            if row and row[0] != "null":
                self.wfile.write(row[0].encode('utf-8'))
            else:
                self.wfile.write(b'null')
        else:
            # Если просит HTML, музыку или другие файлы — отдаем как обычно
            super().do_GET()

    def do_POST(self):
        parsed_path = urlparse(self.path)
        
        # Если интерфейс присылает данные для сохранения
        if parsed_path.path == '/save':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')
            
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("INSERT OR REPLACE INTO saves (id, data) VALUES (1, ?)", (post_data,))
            conn.commit()
            conn.close()
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"success": true}')
        else:
            self.send_error(404, "Not Found")

init_db()

# Запуск сервера
with socketserver.TCPServer(("", PORT), SkillTreeServer) as httpd:
    print(f"Сервер работает! База данных SQLite подключена.")
    print("Открываю браузер...")
    
    # Автоматически открываем браузер при запуске сервера!
    webbrowser.open(f"http://localhost:{PORT}")
    
    # Держим сервер включенным
    httpd.serve_forever()