import webview
import threading
from app import app

def iniciar_flask():

    app.run(host="127.0.0.1", port=5000)

t = threading.Thread(target=iniciar_flask)
t.daemon = True
t.start()


webview.create_window("Coherix", "http://127.0.0.1:5000", maximized=True)
webview.start()
    