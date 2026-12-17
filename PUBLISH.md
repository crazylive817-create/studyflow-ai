# Publish StudyFlow AI — public beta

This package is intended for a supervised demo launch. Do not upload your older local `.env` or API keys. Public live AI and direct Canva OAuth are deliberately disabled. The app includes Heredity sample materials, study planner, browser library, educational links and PDF/PPTX exports. This is not an audited production service.

1. Ask a parent/guardian or administrator to oversee hosting accounts and publication.
2. Create a GitHub repository. Upload the contents of this folder (not the enclosing folder), including `static`, `render.yaml`, `public_server.py`, `server.py`, `visual_exports.py`, `canva_bridge.py`, and `requirements.txt`. Keep the repository private if preferred. Never upload secrets.
3. Open https://dashboard.render.com/ and select New > Web Service. Connect the repository.
4. Runtime: Python. Build command: `pip install -r requirements.txt`. Start command: `python public_server.py`. Choose Free if offered; health check path: `/health`. No API key is required. Alternatively use the included Render Blueprint.
5. Deploy and use the actual HTTPS URL displayed by Render. Check the Heredity demo, planner, PDF/PPTX download and resource links on multiple devices.

Free hosting can sleep or be rate limited. This beta limits request size and concurrency but is not a security audit. Before allowing live AI for students, have an administrator implement age-appropriate safety, authentication, moderation, privacy and data handling review, persistent per-user and global quotas, spending controls, abuse monitoring, and secure secret management. Do not expose the original local server to the internet.
