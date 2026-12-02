# APEX Utility Showcase: demo app

The companion app for the Medium series *Modern Oracle APEX Utilities*. It has one page per post, so every function in this repo can be clicked, inspected and copied.

| Page | Post | Shows |
|---|---|---|
| 1 Home | Part 1 | Setup, `apexVersion`, `isAtLeast` |
| 10 Messages & AJAX | Part 2 | `alertMessages`, `confirm`, spinners, `server.process`, `server.chunk`, `refreshRegions` |
| 20 Everyday helpers | Part 3 | Formatting, BOOLEAN items, strings, named templates, storage, clipboard, tooltip, region messages |
| 30 Interactive Grid | Part 4 | `igUtils`: selection, ranges, ids, refresh, headings, filters |
| 40 IR row selection | Part 5 | `irUtils` with 26.1 row selection |
| 50 / 51 VB-style chains | Parts 6-7 | `vbUtils`: variables, chains, Actions, `callRest` through the proxy, `navigateToPage` |
| 60 JET charts | Part 8 | `apexJetUtils` chart Initialization helpers |

Part 9 (standalone JET / VBCS) has no APEX page. Its examples are in [`/jet`](../jet/README.md).

**Target:** APEX 26.2 on Oracle Database 23ai. Most pages work on 26.1; page 10's single-request refresh needs 26.2.

## Two ways to get the app

1. **Import the APEXlang source (recommended).** [`apexlang/`](apexlang/README.md) holds the whole app as APEXlang, the application definition language added in APEX 26.1. One `apex import` creates the pages, shared components and static files, and its supporting objects create every database object. The only manual step is one Web Credential.
2. **Build it by hand** from the guide below. It's useful for following along in Page Designer, or on a release without APEXlang.

Every database object also has a plain SQL script in [`install/`](install). `install.sql` runs them all in order, and `uninstall.sql` removes them.

---

## 1. Install the database objects

Run `install/install.sql` in SQLcl, or the scripts one by one in this order (SQL Workshop > SQL Scripts):

1. `install/01_tables.sql`: `USX_DEPT`, `USX_EMP`, `USX_SALES`, `USX_NOTES`, `USX_DOCUMENTS`
2. `install/02_seed.sql`: 4 departments, 14 employees, 12 months of sales for 3 regions
3. `install/03_ords_module.sql`: ORDS module `usx/employees/:empno` (GET, PUT), its privilege, and an OAuth client. Note the client id and secret from the final query.
4. `install/04_demo_pkg.sql`: `USX_DEMO_PKG` (AJAX handlers)
5. `../apex-26/vbcs/vb_compat_pkg.sql`: `VB_REST_ENDPOINTS` and `VB_COMPAT_PKG`
6. `install/05_vb_endpoints.sql`: the two demo endpoint rows. Nothing to edit: the host resolves at runtime (`#SELF#`) and the ORDS alias is read from `USER_ORDS_SCHEMAS`.

## 2. Create the app

App Builder > Create > New Application, name **APEX Utility Showcase**, Universal Theme, one blank Home page. Then, in Shared Components:

**Static Application Files**: upload, keeping the folders:

```
apexUtils.js    apexUtils.css    igUtils.js    irUtils.js     (from apex-26/)
vbcs/vbUtils.js                                                (from apex-26/vbcs/)
jet/apexJetUtils.js                                            (from apex-26/jet/)
```

**User Interface Attributes > JavaScript > File URLs** (whole app):

```
#APP_FILES#apexUtils#MIN#.js
#APP_FILES#igUtils#MIN#.js
#APP_FILES#irUtils#MIN#.js
```

**CSS > File URLs**: `#APP_FILES#apexUtils#MIN#.css`

`vbUtils.js` and `apexJetUtils.js` are added only on the pages that use them (50 and 60).

**Web Credentials** (Workspace Utilities): **USX_DEMO_ORDS**, type *OAuth2 Client Credentials Flow*, client id and secret from step 1.3, token URL `https://<host>/ords/<alias>/oauth/token`.

**Application Processes**, all with *Process Point: Ajax Callback*:

| Name | PL/SQL |
|---|---|
| `VB_REST_PROXY` | `vb_compat_pkg.ajax_rest_proxy;` |
| `VB_GET_URL` | `vb_compat_pkg.ajax_get_url;` |
| `RAISE_SALARY` | `usx_demo_pkg.raise_salary;` |

**Outbound network**: the database must be allowed to call your own ORDS host (network ACL, or the instance's allowed hosts on Autonomous Database).

## 3. Build the pages

For each page, paste the matching file from `pages/` into the place its header comment names. Static IDs must match exactly: the scripts look regions up by them.

### Page 1: Home

- Static Content region **Version**, Static ID `versionInfo`.
- A List region linking to pages 10-60.
- *Execute when Page Loads*: `pages/page01_home.js`.

### Page 10: Messages & AJAX

- Region **Main** (Static ID `main`) holding:
  - Textarea `P10_NOTE`, Textarea `P10_LONG_TEXT`
  - Buttons, each with a DA *Click > Execute JavaScript Code* calling the function shown:
    `btnSuccess` → `demoSuccess()`, `btnError` → `demoError()`, `btnConfirm` → `demoConfirm()`, `btnSpinner` → `demoSpinner()`, `btnLoader` → `demoLoader()`, `btnSaveNote` → `demoSaveNote()`, `btnSaveDoc` → `demoSaveDoc()`, `btnRefreshAll` → `demoRefreshAll()`
- Cards region on `USX_EMP`, Static ID `empCards`
- Chart region (Line) on `USX_SALES`, Static ID `salesChart`
- Interactive Grid (read-only) on `USX_EMP`, Static ID `empGrid`
- Classic Report on `USX_NOTES` (newest first), Static ID `notesReport`
- Static Content region, Static ID `emptyRegion`, no content
- Static Content region, Static ID `hiddenRegion`, Server-side Condition *Never*
- Page processes, *Ajax Callback*: `SAVE_NOTE` → `usx_demo_pkg.save_note;`, `SAVE_DOC` → `usx_demo_pkg.save_doc;`
- *Function and Global Variable Declaration*: `pages/page10_messages_ajax.js`

### Page 20: Everyday helpers

- Form source: table `USX_EMP`, primary key item `P20_EMPNO` (default 7839), with a *Form - Initialization* process.
- Items: `P20_AMOUNT` (Number), `P20_CURRENCY` (Select List: USD, EUR, INR, JPY), `P20_IS_ACTIVE` (Switch, column `IS_ACTIVE`), `P20_IS_MANAGER` (Switch, column `IS_MANAGER`, On `Y` / Off `N`), `P20_INITIALS`, `P20_INVOICE_NO` (Display Only, default `INV-1042`), `P20_SEARCH`
- Static Content regions: `output`, `avatarSlot`, `salesWidget` (about 200px tall), **Products** (HTML from the comment above `initTooltips` in the script)
- Region Display Selector over two Static Content regions `tabOne`, `tabTwo`
- Buttons → `demoFormatting()`, `demoBooleans()`, `demoStrings()`, `demoTemplate()`, `demoStorage()`, `demoClipboard()`, `demoRegionMessages()`, `demoToggleTab()`
- *Function and Global Variable Declaration*: `pages/page20_helpers.js`; *Execute when Page Loads*: `initTooltips(); initSearch();`

### Page 30: Interactive Grid

- Interactive Grid, editable, on `USX_EMP`, primary key `EMPNO`, Static ID `empGrid`, Pagination *Page*
- Items: `P30_SELECTED_IDS`, `P30_SELECTED_COUNT` (Display Only), `P30_CURRENCY` (Select List USD/EUR, DA on Change → `demoHeading()`), `P30_DEPT_FILTER` (LOV on `USX_DEPT`, DA on Change → `demoFilter()`)
- Buttons → `demoSelectedIds()`, `demoSetSelection()`, `demoClearSelection()`, `demoRanges()`, `demoPageIds()`, `demoAllIds()`, `demoRaise()`, `demoRefreshChanged()`
- *Function and Global Variable Declaration*: `pages/page30_interactive_grid.js`; *Execute when Page Loads*: `initPage30();`

### Page 40: IR row selection (26.1+)

- Interactive Report on `USX_EMP`, Static ID `empIR`. In its **Row Selector** column: *Enable Multi Select* On, *Show Select All* On, *Current Selection Page Item* `P40_SELECTED`
- Items: `P40_SELECTED` (Hidden), `P40_SELECTED_COUNT` (Display Only)
- Buttons: **Give 5% raise**, Static ID `processSelected` → `raiseSelected()`; others → `demoSetSelection()`, `demoSelectAll()`, `demoClear()`, `demoInfo()`
- *Function and Global Variable Declaration*: `pages/page40_ir_selection.js`; *Execute when Page Loads*: `initPage40();`

### Page 50: VB-style chains

- *JavaScript File URLs*: `#APP_FILES#vbcs/vbUtils#MIN#.js`
- Items: `P50_EMPNO` (Select List: `select ename d, empno r from usx_emp order by 1`, default 7839), `P50_ENAME`, `P50_JOB`, `P50_SAL` (Number)
- Buttons with Static IDs `loadBtn`, `saveBtn`, `openBtn` (*Action: Defined by Dynamic Action*, no DAs: `vb.bind` wires them)
- Cards region on `USX_EMP`, Static ID `empCards`
- *Execute when Page Loads*: `pages/page50_vbcs_chains.js`

### Page 51: Employee detail

- Item `P51_EMPNO` (Display Only), plus any read-only region on `USX_EMP where empno = :P51_EMPNO`
- Page attribute **Page Access Protection**: *Arguments Must Have Checksum*. That's the point of this page: a URL built in JavaScript would be rejected, the one from `navigateToPage` works.

### Page 60: JET charts

- *JavaScript File URLs*: `#APP_FILES#jet/apexJetUtils#MIN#.js`
- Item `P60_BUDGET` (Number, default 1000000), DA on Change → *Refresh* region `salesChart`
- Chart region, Line, Static ID `salesChart`, series from `select region, month_dt, revenue from usx_sales order by month_dt` (Series Name `REGION`, Label `MONTH_DT`, Value `REVENUE`). Set **Time Axis Type** to *Enabled* so the X axis receives dates.
- *Initialization JavaScript Function*: the function in `pages/page60_chart_init.js`

## 4. Keep the APEXlang source in sync

If you change the hand-built app, export it from App Builder in APEXlang format and port the change into `apexlang/build.py`, which generates the committed source.

## Testing status

- The page scripts parse, and page 50's chains are exercised end to end against a mocked APEX in `apex-26/test/demo.test.js`.
- The APEXlang source passes `apexlang/apxlint.py`, an offline check against Oracle's published APEXlang inventory. It hasn't been through SQLcl's `apex validate` yet. Run `apexlang/validate.sh` first.
- The SQL scripts and the app have **not** been run on a live APEX 26.2 instance yet. Use a dev workspace first.
