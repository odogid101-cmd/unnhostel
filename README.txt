UNN HOSTEL ASSISTANT — SPLIT DEPLOYMENT (GITHUB PAGES + RENDER)

This is the arrangement requested:
- GitHub Pages hosts index.html, styles.css and app.js as a static website.
- Render runs app.py and the Playwright browser service.
- app.js calls the external Render API URL directly.

ALL FILES IN ONE REPOSITORY ROOT
app.py
index.html
app.js
styles.css
requirements.txt
Dockerfile
render.yaml
README.txt

STEP 1 — GITHUB
1. Create a public GitHub repository, e.g. UNN-Hostel-Assistant.
2. Upload all eight files directly to the repository root. Do not create folders.
3. In repository Settings > Pages, choose Deploy from a branch, select main and /(root), then Save.
4. Wait for GitHub Pages to publish. Copy the website URL it gives you.

STEP 2 — RENDER API
1. In Render, create a new Blueprint from the same GitHub repository.
2. Set ACCESS_PIN to a long private PIN that is NOT your UNN password, matric number, or RRR.
3. Set FRONTEND_ORIGIN to the exact GitHub Pages origin, e.g. https://YOUR-USERNAME.github.io
   For a project site the browser origin is still https://YOUR-USERNAME.github.io (not the /repository path).
4. Deploy. Render will build the Dockerfile and start the Python/Playwright API.
5. Copy the Render service base URL, e.g. https://unn-hostel-assistant-api.onrender.com.

STEP 3 — CONNECT THE FRONTEND TO RENDER
1. Open app.js in GitHub.
2. Find this line:
   const API_BASE = "https://YOUR-RENDER-SERVICE.onrender.com";
3. Replace the example with your actual Render service URL. Do not add a trailing slash.
4. Commit the change. GitHub Pages will republish the updated frontend.
5. Open your GitHub Pages website URL, enter your private access PIN, and select Open UNN portal.

IMPORTANT
- GitHub Pages cannot run Python or Playwright. Render is required for app.py and the remote browser.
- No database is required by this version.
- This is a single shared browser session, not a multi-user allocation platform.
- This tool does not automatically submit repeated hostel allocation requests or retry after a timeout. A timeout may mean the request is still processing. It does not guarantee invoice generation; verify on the official UNN portal.
- Keep the Render URL and access PIN private. Do not commit secrets to GitHub.
- The Render browser session may be lost if the service restarts or sleeps.
- This is not an official UNN service. Use the portal in accordance with university rules.
