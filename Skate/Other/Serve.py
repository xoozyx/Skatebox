"""Tiny local server for the skate game. Run:  python Other/Serve.py   (or double-click it). Only for working on the game on your own computer: it is not needed on a web host such as GitHub Pages."""
import http.server, socketserver, threading, webbrowser, os

PORT = 8000
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the project folder (this file is in Other/)
import importlib.util, sys
sys.path.insert(0, os.path.join(os.getcwd(), 'Other'))
_spec = importlib.util.spec_from_file_location('update_embed', os.path.join(os.getcwd(), 'Other', 'Update Embed.py'))  # the file name has a space, so it is loaded by its path
update_embed = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(update_embed)
if update_embed.update():
    print('Embedded images in index.html refreshed from Assets/')

# If the Chat folder sits next to this game folder (like in the GitHub project: Skate/ and Chat/),
# serve the folder above both, so the in-game chat (../Chat/index.html) works here too.
GAME = os.getcwd()
TOP = os.path.dirname(GAME)
WITH_CHAT = os.path.isfile(os.path.join(TOP, 'Chat', 'index.html'))
ROOT = TOP if WITH_CHAT else GAME
PAGE = (os.path.basename(GAME) + '/index.html') if WITH_CHAT else 'index.html'

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)
    def log_message(self, *args):
        pass

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as srv:
    url = f"http://127.0.0.1:{PORT}/{PAGE}"
    print(f"Skatepark running at {url}  (Ctrl+C to stop)")
    if not WITH_CHAT:
        print("(no Chat folder next to this folder: the in-game chat will say CHAT NOT FOUND)")
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBye!")
