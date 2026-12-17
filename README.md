# StudyFlow AI
A responsive, local-first study web app for desktop, tablet and mobile browsers. It is a working starter project, not a hosted service or an Android APK.

## One-click Windows launcher
Extract the entire ZIP, then double-click `START STUDYFLOW.bat` in the extracted studyflow folder. Python 3.10+ must be installed. The launcher checks dependencies, installs missing packages, and opens the browser. Keep its window open. Do not double-click JavaScript files.

## Start on a PC (Python 3.10+)
1. Extract the ZIP. Open a terminal in the `studyflow` folder.
2. Install dependencies: `python -m pip install -r requirements.txt`
3. Start: `python server.py`
4. Open http://127.0.0.1:8765 in a browser. Click **Try Heredity demo**; PDF and PPTX exports work without an AI key. The planner and resource directory also work without a key.

## Enable live AI (adult/administrator setup)
Copy `.env.example` to `.env` in the project folder. Have an authorized adult/administrator create an OpenAI API project and key at https://platform.openai.com/api-keys, configure billing and usage limits, then enter the key in the local `.env` file. Restart the server. `OPENAI_MODEL` is configurable; choose a model available to your account that supports Responses API web search. API calls and web search may incur separate costs; a ChatGPT subscription does not include API credits. Do not send keys in chat, commit `.env`, or expose it in browser code. Do not enter personal or sensitive student data. The app sends topic, subject, curriculum, language and difficulty to the API when live generation is enabled. The starter includes age-appropriate prompt instructions, but a public student product requires stronger safety, moderation, privacy and access controls.

## Features
- AI study studio: notes, competency-based questions with solutions, practice papers, flashcards and explanations. The offline demo is limited to original Heredity content in English.
- Resource explorer: curated official/educational website links, with per-site Google search. AI web search uses the Responses API and displays links to returned citations. No guarantee every site is indexed, accessible, or integrated. It does not bypass paywalls or reproduce textbooks.
- Study planner: date-based revision schedule, completion checkboxes, browser-local saving. No AI key required.
- Exports: genuine PDF and editable 16:9 PPTX, generated on the server. Design uses a consistent teal/navy theme. English exports are supported; PDF rendering of Hindi/Marathi and other complex scripts is not guaranteed without suitable fonts and shaping. PPTX may require appropriate device fonts. Review results before sharing.
- My library: local browser storage, no account or cloud synchronization.

## Tablet / mobile
The layout adapts to screen size. To test on the same trusted Wi-Fi, set STUDYFLOW_HOST=0.0.0.0 in `.env`, restart, and open http://YOUR_PC_LAN_IP:8765 on the other device. Allow firewall access only on a private network. **Do not expose this development server to the public internet**, especially with a funded API key. Only trusted devices should access it. For secure cross-device access and PWA installation on mobile, deploy with HTTPS, authentication, rate limits, secret management and appropriate privacy/safety controls. The manifest and service worker support the installable web-app shell on compatible browsers over HTTPS or localhost. No native app store build is included.

## Key implementation notes
- All AI calls are server-side. No key is shipped.
- The live AI path is not tested against a funded API account; demo and local export endpoints can be tested without credentials.
- Study content is generated, not certified official previous-year questions. Review original sources and marking schemes.
- Source references: https://developers.openai.com/api/docs/guides/tools-web-search ; https://cbseacademic.nic.in/cbe/assessment.html

## Template gallery (v2)
Open **Template gallery** in the sidebar, switch between PDF and PowerPoint, click Preview, then Use this design. Each format has an independently saved selection. The gallery includes four original designs and sample exports. Samples are fixed Heredity content, not previews of newly generated topics. Export your own content using the chosen theme. Dark PDF uses more ink; choose Academic Atlas or Exam Focus for printing.

Design inspiration (not copied templates): https://www.canva.com/collection/study/ and https://slidesgo.com/education .

To upgrade: stop the old server, extract this release into a new folder, and copy your existing `.env` privately to the new studyflow folder if configured. Do not share that file. Start with START STUDYFLOW.bat. Browser storage is retained if you use the same browser and local address. Refresh with Ctrl+F5 if the old interface appears.

## Canva studio (v3)
After creating notes, choose **Edit with Canva**. Manual workflow: download PPTX, open Canva, upload it, and customize. You can also copy a study brief into Canva's AI presentation maker if eligible. The brief is editable and capped at 5,000 characters; review any omitted content and check the facts. Canva can change fonts/layouts during import. Canva exports are downloaded from Canva itself; the app's original PDF/PPTX exports remain available.

Optional direct import (administrator configuration, single-user local PC only): create an Outside Canva app via the Canva Developer Portal, register `http://127.0.0.1:8765/api/canva/callback` as the exact redirect URL, enable `design:content:write`, and privately set `CANVA_CLIENT_ID` and `CANVA_CLIENT_SECRET` in `.env`. Keep `STUDYFLOW_HOST=127.0.0.1` and PORT=8765 (or update the redirect consistently). Restart, open Canva studio, click Connect Canva, follow the authorization link, then return to the app. Tokens stay in server memory until disconnect or restart. This is not multi-user production authentication. To revoke access fully, manage permissions in Canva. Do not put credentials in the browser or share them. Direct import uses Canva's official `/imports` API. Direct Canva AI generation uses the optional `/generations` preview API; only an administrator should enable `CANVA_ENABLE_GENERATION=true` for an eligible development integration. It can consume AI credits, is not approved for public integration release, and may change or omit study content. No live credentials or account are provided. Manual import is available even if API access is unavailable.

Docs: https://www.canva.dev/docs/apps/rest-apis/authentication/ ; https://www.canva.dev/docs/apps/rest-apis/reference/design-imports/ ; https://www.canva.dev/docs/apps/rest-apis/reference/generations/ ; https://www.canva.com/en_in/help/powerpoint-import/

## V4 Visual Edition — in-place upgrade

1. Stop the old server (Ctrl+C) and back up your existing studyflow folder.
2. Extract the new ZIP, copy everything inside the new studyflow folder into your existing studyflow folder and replace matching files. Do not delete your existing `.env`. This archive does not include a real `.env` file. Keep the same browser and localhost port to retain browser-local library and plans.
3. Run START STUDYFLOW.bat from your original folder and refresh with Ctrl+F5. The status should say `4.0 Visual Edition` and new files have `-Visual-V4` in their name. If the old server is still running, close it before launching the new one.
4. Pick Competency questions and try the Heredity demo (demo mode without an API key), or generate any topic with a configured API. Export again; previously downloaded PDFs do not change.

V4 exports use original card-based layouts, marks labels, separate answer pages for question sections, and an editable PowerPoint design. The built-in Heredity practice example includes an accurate Punnett square. Arbitrary subject diagrams are not generated automatically. Canva remains an optional editing/import workflow; the native exports are not rendered by Canva. Unicode support depends on installed fonts; complex scripts such as Hindi are not fully verified. The local app is not a public production server.

## V5 Learning Atlas update (17 December 2026)

Spark Canvas is the new default for PDF and PPTX, with a chapter map made from section headings, pastel concept cards and verified Heredity demo diagram. Existing templates are still available. The demo button works even when an API key is configured. No live Spark Study or Canva rendering engine is included. The design is original, inspired by visual study tools. No credentials are bundled. Stop your old server, back up your folder, extract this ZIP, then copy the contents of studyflow into your existing folder. Keep your .env file. Restart with START STUDYFLOW.bat and refresh with Ctrl+F5. The sidebar should show V5 / LEARNING ATLAS. Newly generated downloads include Learning-V5 in the name. Existing downloads do not change. Browser library and planner data remain tied to the same browser and localhost port. Live API usage is not tested by the demo. 
