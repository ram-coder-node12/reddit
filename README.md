# Runable Reddit Analytics

A Flask web app that analyzes Reddit comment history and highlights keyword hits.

## Local setup

1. Install dependencies:
   ```powershell
   cd "c:\Users\RAM BEZAWADA\OneDrive\Desktop\React(Term-3)\reddit"
   py -m pip install -r requirements.txt
   ```

2. Create a `.env` file if missing:
   ```text
   FLASK_SECRET_KEY=your_secret_key_here
   ```

3. Run locally:
   ```powershell
   py app.py
   ```

4. Open in browser:
   `http://127.0.0.1:5000`

## Deploy to Render / Heroku / Railway

This app is ready for deployment with a `Procfile` and `requirements.txt`.

### Render
- Create a new Web Service
- Connect your GitHub repo
- Set build command: `pip install -r requirements.txt`
- Set start command: `gunicorn app:app`
- Add environment variable:
  - `FLASK_SECRET_KEY`

### Heroku
- `heroku create`
- `git push heroku main`
- `heroku config:set FLASK_SECRET_KEY=your_secret_key`

### Railway
- Create a new project and deploy from GitHub
- Set Environment Variable `FLASK_SECRET_KEY`
- Railway will use the `Procfile` to start the app.

## Notes

- The app reads Reddit comments via the public Reddit JSON API.
- No Gemini API integration is required in this version.
