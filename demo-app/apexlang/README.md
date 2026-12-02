# APEX Utility Showcase — APEXlang source (APEX 26.2)

The demo app for the *Modern Oracle APEX Utilities* series, written in **APEXlang**, the application definition language introduced in APEX 26.1. Instead of building the app by hand from [`../README.md`](../README.md), you import this folder and APEX creates the whole thing: pages, shared components, static files and every database object.

```
apexlang/
├── apex-utility-showcase/   generated APEXlang app (import this)
├── build.py                 generator: rebuilds the app from the repo's sources
├── apxlint.py               offline linter against Oracle's APEXlang inventory
├── validate.sh              SQLcl: apex validate
├── deploy.sh                SQLcl: apex import + supporting objects
└── template/                Oracle's example-0 starter (theme, login, icons), UPL 1.0
```

## What's in the app

| Page | Shows | Post |
|---|---|---|
| 1 Home | version detection, links to every page | Part 1 |
| 10 Messages and AJAX | `alertMessages`, `confirm`, spinners, `server.process`, `server.chunk`, `refreshRegions` | Part 2 |
| 20 Everyday helpers | formatting, BOOLEAN items, strings, named templates, storage, clipboard, tooltip, region messages | Part 3 |
| 30 Interactive Grid | `igUtils` (editable grid on `USX_EMP`) | Part 4 |
| 40 IR row selection | `irUtils` + the 26.1 Row Selector column | Part 5 |
| 50 / 51 VB-style chains | `vbUtils`: variables, chains, `callRest` through the PL/SQL proxy, `navigateToPage` into a checksum-protected page | Parts 6-7 |
| 60 JET charts | `apexJetUtils` chart Initialization helpers | Part 8 |

Shared components: navigation menu, application processes `VB_REST_PROXY`, `VB_GET_URL` and `RAISE_SALARY`, and static files for every library in `apex-26/`.

**Supporting objects** (installed automatically on import) create every database object from [`../install/`](../install): tables `USX_DEPT`, `USX_EMP`, `USX_SALES`, `USX_NOTES`, `USX_DOCUMENTS` and `VB_REST_ENDPOINTS`; seed data; packages `USX_DEMO_PKG` and `VB_COMPAT_PKG`; the ORDS module `usx.demo` with its privilege, role and OAuth client; and the endpoint rows. Deinstalling the app drops them all. To install the schema without the app, run `../install/install.sql`.

## Requirements

- APEX **26.2** (the source targets the 26.2 metadata, `mmdVersion 26.2.0+3479`)
- Oracle Database **23ai** or later (native `BOOLEAN` column)
- ORDS-enabled schema
- **SQLcl 26.1.2+** for `validate.sh` / `deploy.sh`, or the SQL Developer extension for VS Code

## Install

```bash
cd demo-app/apexlang
SQLCL_BIN=/path/to/sqlcl/bin/sql ./validate.sh
SQLCL_BIN=/path/to/sqlcl/bin/sql SQLCL_CONNECTION_STRING='user/pass@//host:1521/service' ./deploy.sh
```

Or use App Builder > Import, choose the APEXlang format, and select the `apex-utility-showcase` folder (zipped). Install the supporting objects when prompted.

**One manual step after importing.** Create the Web Credential **USX_DEMO_ORDS** (Workspace Utilities > Web Credentials):

- Type: *OAuth2 Client Credentials Flow*
- Client ID / Secret: `select client_id, client_secret from user_ords_clients where name = 'usx_apex_client'`
- Token URL: `https://<host>/ords/<schema-alias>/oauth/token`

Secrets don't belong in source control, so this credential isn't part of the app. Pages 50 and 51 are the only pages that need it. Also make sure the database may call its own host (network ACL, or the instance's allowed hosts on Autonomous Database).

## Rebuilding

Don't edit `apex-utility-showcase/` by hand. Change the sources and regenerate:

```bash
python3 build.py
python3 apxlint.py <oracle/skills>/apex/apexlang-26-2-inventory/assets apex-utility-showcase
./validate.sh
```

The sources are:

- page JavaScript: `demo-app/pages/*.js`
- libraries: `apex-26/**`
- database objects: `demo-app/install/*.sql`
- page layout: `build.py`

If you change the app in App Builder instead, export it as APEXlang over this folder and port the change back into `build.py`. Otherwise the next build overwrites it.

## About `apxlint.py`

Until someone runs `apex validate`, the source is checked by `apxlint.py`. It parses every `.apx` file and checks it against Oracle's published APEXlang inventory ([oracle/skills](https://github.com/oracle/skills), `apex/apexlang-26-2-inventory`):

- every component type exists
- every group exists, and every property exists in its group
- every enum value is one the inventory lists
- the structural rules of the grammar: one property per line, closing brackets on their own lines, balanced nesting

It reports zero errors on Oracle's three example applications (about 49,000 lines) and on this app.

**It is not the compiler.** It doesn't check cross-component references (`@emp-grid`), conditional rules, plug-in `settings` groups, or SQL. `apex validate` is still the real gate.

## Status

- `apxlint.py`: passes.
- `apex validate`: **not yet run**. SQLcl couldn't be downloaded in the environment this was generated in. Run `./validate.sh` first, and expect to fix a few properties the inventory doesn't fully describe.
- Import into a live 26.2 workspace: not yet done.
