import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from game import Game2048

# Global game state
current_game = None
history = []

class GameRequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_OPTIONS(self):
        self._send_json({}, status=204)

    def do_GET(self):
        global current_game
        if self.path == '/game/state':
            if current_game is None:
                self._send_json({"error": "No active game. Start a game with POST /game/new."}, status=400)
                return
            self._send_json(current_game.get_state())
        elif self.path == '/game/history':
            self._send_json({"moves": history})
        else:
            self._send_json({"error": "Not Found"}, status=404)

    def do_POST(self):
        global current_game, history
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        try:
            data = json.loads(post_data) if post_data else {}
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON"}, status=400)
            return

        if self.path == '/game/new':
            seed = data.get('seed')
            if seed is None:
                self._send_json({"error": "Seed is required"}, status=400)
                return

            # Initialize new game
            current_game = Game2048(seed)
            history = []
            self._send_json({
                "success": True,
                "seed": seed,
                **current_game.get_state()
            })

        elif self.path == '/game/move':
            if current_game is None:
                self._send_json({"error": "No active game. Start a game with POST /game/new."}, status=400)
                return

            direction = data.get('direction')
            if direction not in ['up', 'down', 'left', 'right']:
                self._send_json({"error": "Invalid direction. Expected one of: up, down, left, right."}, status=400)
                return

            try:
                changed, success = current_game.move(direction)
                if not success:
                    self._send_json({"error": "Game is over"}, status=400)
                    return

                if changed:
                    history.append({
                        "move": current_game.move_count,
                        "direction": direction,
                        "changed": True
                    })

                self._send_json({
                    "success": True,
                    "direction": direction,
                    "changed": changed,
                    **current_game.get_state()
                })
            except Exception as e:
                self._send_json({"error": str(e)}, status=500)
        else:
            self._send_json({"error": "Not Found"}, status=404)

def run(server_class=HTTPServer, handler_class=GameRequestHandler, port=8000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"Starting 2048 server on port {port}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()

if __name__ == '__main__':
    run()
