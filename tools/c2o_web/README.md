# c2o_web: the engineering tools on the web

MIT (`tools/LICENSE`). Serves every installed C2O engineering tool at `tools.<domain>` on c2o.live
(one page per tool at `/<tool>`), or at http://localhost:8100 on a laptop:

```bash
pip install -e tools/c2o_core -e "tools/c2o_web[iap]" -e tools/thermnet   # and any other tools
c2o-web --list                     # the tools found
c2o-web                            # http://127.0.0.1:8100, no sign-in (C2O_WEB_AUTH=local)
pytest tools/c2o_web/tests
```

Design, user model, limits and settings: `docs/plan_2026-12/TOOLS_WEB.md`. Deployment:
`deploy/gcp/README.md`, "Engineering tools (tools.c2o.live)"; image: `Dockerfile` here.
