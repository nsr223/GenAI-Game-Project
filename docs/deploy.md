# Hosting the game (Vercel)

The whole game is one FastAPI/Gradio app (`frontend/server.py`). Vercel runs it as a single Python
function (`[tool.vercel] entrypoint` in `pyproject.toml`, timeout in `vercel.json`) and serves
`public/static/` from its CDN. The function runs in Frankfurt (`regions` in `vercel.json`); the first request after a pause takes a few seconds (cold start). The Hobby plan is free.

Why this works serverless: saves live in the browser (signed tokens), so the server keeps no state,
and dialogue goes through the plain `POST /dialogue/talk|topic` route instead of Gradio's two-step
queue (POST, then an event stream that must reach the same process).

## Environment variables (Vercel → Project → Settings → Environment Variables)

| Name | Value |
|---|---|
| `LLM_PROVIDER` | `openrouter` (the repo default is set in `.env.example`; production sets its own) |
| `OPENROUTER_API_KEY` | your key from openrouter.ai/keys (set a **credit limit** on the key: the URL is public) |
| `OPENROUTER_MODEL` | the model to use, e.g. `deepseek/deepseek-v4.1-flash-1017` (cheap). Free until 15.12.2026: `meta/muse-ember-1.1:free` |
| `OPENROUTER_REASONING` | recommended `none` (thinking off: faster, replies are not cut off). Models that require thinking (e.g. `meta/muse-ember-1.1:free`) are stepped up to `minimal` automatically. Empty sends nothing, then thinking can use up `LLM_MAX_TOKENS` and replies come back empty |
| `SAVE_SECRET` | **required**: 32+ random characters, e.g. `openssl rand -hex 32`. Without it every instance signs saves with its own key and saves break |

Never commit these values. After changing a variable, redeploy.

## Deploying

**A. From a checkout with the Vercel CLI** (no GitHub permissions needed):

```bash
npx vercel login          # once
npx vercel link           # once: create/link the project
tools/vercel_deploy.sh    # every time you want to publish the current checkout
```

`tools/vercel_deploy.sh` copies `frontend/static/` to `public/static/` (git-ignored) before `vercel deploy --prod`.
Only files in `public/` are served from the CDN with caching; without the copy every static file goes through
the Python function (measured: 0.4 to 2 s per file instead of a few ms, and `[tool.vercel.fastapi.static] cdn = true`
did not change that with Gradio's middleware).

**B. Automatic deploys from GitHub**: the repository owner installs the Vercel GitHub app for this
repository; then import the repo in Vercel and set the production branch (e.g. `dev`).

**C. Automatic deploys from GitHub Actions** (`.github/workflows/deploy.yml`): every push to `dev`
(every merged PR) runs `tools/vercel_deploy.sh`, so the live game is updated 1 to 2 minutes after a merge.
Needs one repository secret, `VERCEL_TOKEN` (a Vercel token from the account that owns the project;
Settings > Secrets and variables > Actions). The project and team IDs are in the workflow file, they are not secret.
Actions > Deploy to Vercel > Run workflow redeploys by hand (e.g. after changing environment variables).

## Running it like Vercel locally

```bash
LLM_PROVIDER=fake SAVE_SECRET=$(openssl rand -hex 32) uv run uvicorn frontend.server:app
```
