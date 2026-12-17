import os
import sys
import subprocess

# Point python to find libraries in the local package path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "venv/lib/python3.9/site-packages"))

def app(environ, start_response):
    """This function acts as the WSGI server entry point that Vercel looks for."""
    # Trigger Streamlit execution in a subprocess bound to Vercel's port environment
    port = os.environ.get("PORT", "8000")
    
    # We spin up streamlit headlessly
    cmd = f"streamlit run app.py --server.port {port} --server.address 0.0.0.0 --server.headless true"
    subprocess.Popen(cmd, shell=True)
    
    status = '200 OK'
    headers = [('Content-type', 'text/html; charset=utf-8')]
    start_response(status, headers)
    return [b"Streamlit server is boot-strapping on Vercel!"]
