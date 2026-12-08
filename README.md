# Pixel Motion Studio
Upload a photo and download a 5-second vertical MP4 with pixel-style effect, animated hearts, and cinematic zoom.

Render Build Command: `pip install -r requirements.txt`
Render Start Command: `gunicorn app:app --workers 1 --threads 2 --timeout 180`

Upload the contents of this folder to the ROOT of your GitHub repository. `app.py`, `requirements.txt`, `render.yaml`, and `templates/index.html` must be in the shown locations.

Local run: `pip install -r requirements.txt` then `python app.py`.
