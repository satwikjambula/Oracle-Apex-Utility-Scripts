#!/usr/bin/env python3
"""Generate the APEX Utility Showcase as an APEXlang (APEX 26.2) source tree.

Single sources of truth, pulled in at build time:
  demo-app/pages/*.js          page JavaScript (also used by the Medium posts)
  apex-26/**                   the utility libraries (shipped as static application files)
  demo-app/install/*.sql       database objects (shipped as supporting objects, auto-installed)
  template/                    base theme, login page, icons, component settings from
                               Oracle's APEXlang example-0 (UPL 1.0, see template/NOTICE)

usage:  python3 build.py            -> writes ./apex-utility-showcase/
Then:   ./validate.sh   (SQLcl 26.1.2+: apex validate -input apex-utility-showcase)
"""
import json, pathlib, re, shutil, textwrap

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = HERE / "apex-utility-showcase"
TEMPLATE = HERE / "template"
I = "    "


# ----------------------------------------------------------------------------- helpers
def ml(name, code, lang, depth):
    """Multiline property:  name:\\n    ```lang\\n    ...\\n    ```"""
    pad = I * depth
    body = textwrap.dedent(code).strip("\n").replace("```", "\\```")
    lines = [f"{pad}{name}:", f"{pad}{I}```{lang}"]
    lines += [(f"{pad}{I}{l}" if l.strip() else "") for l in body.splitlines()]
    lines.append(f"{pad}{I}```")
    return "\n".join(lines)


def arr(name, values, depth):
    pad = I * depth
    return "\n".join([f"{pad}{name}: ["] + [f"{pad}{I}{v}" for v in values] + [f"{pad}]"])


def js(name):
    return (REPO / "demo-app" / "pages" / name).read_text()


def strip_js_comments_header(code):
    """Drop leading // comment lines (page-file headers meant for humans)."""
    lines = code.splitlines()
    while lines and (lines[0].startswith("//") or not lines[0].strip()):
        lines.pop(0)
    return "\n".join(lines)


def page(num, name, alias, body, title=None, js_files=None, js_global=None, js_load=None,
         access=None, group=None):
    parts = [f"page {num} (", f"{I}name: {name}", f"{I}alias: {alias}", f"{I}title: {title or name}"]
    parts += [f"{I}appearance {{", f"{I*2}pageTemplate: @/standard", f"{I*2}templateOptions: #DEFAULT#", f"{I}}}"]
    if js_files or js_global or js_load:
        parts.append(f"{I}javaScript {{")
        if js_files:
            parts.append(f"{I*2}fileUrls: {js_files}")
        if js_global:
            parts.append(ml("functionAndGlobalVariableDeclaration", js_global, "javascript", 2))
        if js_load:
            parts.append(ml("executeWhenPageLoads", js_load, "javascript", 2))
        parts.append(f"{I}}}")
    if access:
        parts += [f"{I}security {{", f"{I*2}pageAccessProtection: {access}", f"{I}}}"]
    parts.append("")
    parts.append(textwrap.indent(textwrap.dedent(body).strip("\n"), I))
    parts += ["", ")", ""]
    return "\n".join(parts)


def static_region(ident, name, seq, html="", dom_id=None, slot="contentBody", template="@/standard",
                  extra="", title=True):
    lines = [f"region {ident} (", f"{I}name: {name}"]
    if title:
        lines.append(f"{I}title: {name}")
    lines += [f"{I}type: staticContent"]
    if html:
        lines += [f"{I}source {{", ml("htmlCode", html, "html", 2), f"{I}}}"]
    lines += [f"{I}layout {{", f"{I*2}sequence: {seq}", f"{I*2}slot: {slot}", f"{I}}}",
              f"{I}appearance {{", f"{I*2}template: {template}", f"{I*2}templateOptions: #DEFAULT#", f"{I}}}"]
    if dom_id:
        lines += [f"{I}advanced {{", f"{I*2}htmlDomId: {dom_id}", f"{I}}}"]
    if extra:
        lines.append(textwrap.indent(textwrap.dedent(extra).strip("\n"), I))
    lines.append(")")
    return "\n".join(lines) + "\n"


def button(ident, label, region, seq, dom_id, hot=False, slot="next"):
    return textwrap.dedent(f"""\
        button {ident} (
            buttonName: {ident.upper().replace('-', '_')}
            label: {label}
            layout {{
                sequence: {seq}
                region: @{region}
                slot: {slot}
            }}
            appearance {{
                buttonTemplate: @/text
                hot: {'true' if hot else 'false'}
                templateOptions: #DEFAULT#
            }}
            behavior {{
                action: definedByDynamicAction
                warnOnUnsavedChanges: doNotCheck
            }}
            advanced {{
                htmlDomId: {dom_id}
            }}
        )
        """)


def item(ident, itype, label, region, seq, extra=""):
    lines = [f"pageItem {ident} (", f"{I}type: {itype}"]
    if itype != "hidden":
        lines += [f"{I}label {{", f"{I*2}label: {label}", f"{I*2}alignment: left", f"{I}}}"]
    lines += [f"{I}layout {{", f"{I*2}sequence: {seq}", f"{I*2}region: @{region}", f"{I*2}slot: regionBody", f"{I}}}"]
    if itype != "hidden":
        lines += [f"{I}appearance {{", f"{I*2}template: @/optional-floating", f"{I*2}templateOptions: #DEFAULT#", f"{I}}}"]
    if extra:
        lines.append(textwrap.indent(textwrap.dedent(extra).strip("\n"), I))
    lines.append(")")
    return "\n".join(lines) + "\n"


def default_static(value):
    return f"default {{\n{I}type: static\n{I}staticValue: {value}\n}}"


def source_sql(sql, datatype=None):
    s = ["source {", f"{I}type: sqlQuerySingleValue", ml("sqlQuery", sql, "sql", 1), "}"]
    if datatype:
        s += ["sessionState {", f"{I}dataType: {datatype}", "}"]
    return "\n".join(s)


def lov_sql(sql, null_value=False):
    s = ["lov {", f"{I}type: sqlQuery", ml("sqlQuery", sql, "sql", 1),
         f"{I}displayExtraValues: false", f"{I}displayNullValue: {'true' if null_value else 'false'}", "}"]
    return "\n".join(s)


def ajax_process(ident, name, plsql, seq):
    return "\n".join([
        f"process {ident} (", f"{I}name: {name}", f"{I}type: executeCode",
        f"{I}source {{", f"{I*2}location: localDatabase", f"{I*2}language: plsql", ml("plsqlCode", plsql, "plsql", 2), f"{I}}}",
        f"{I}execution {{", f"{I*2}sequence: {seq}", f"{I*2}point: ajaxCallback", f"{I}}}", ")", ""])


def wire(pairs):
    """executeWhenPageLoads snippet: click handlers for button DOM ids."""
    return "\n".join(f'apex.jQuery("#{dom}").on("click", () => {fn}());' for dom, fn in pairs)


def emp_cards(ident="emp-cards", dom="empCards", seq=30):
    return textwrap.dedent(f"""\
        region {ident} (
            name: Employees
            title: Employees
            type: cards
            source {{
                location: localDatabase
                type: sqlQuery
                sqlQuery:
                    ```sql
                    select empno, ename, job, sal, deptno
                      from usx_emp
                     order by ename
                    ```
            }}
            layout {{
                sequence: {seq}
                slot: contentBody
            }}
            appearance {{
                template: @/standard
                templateOptions: #DEFAULT#
            }}
            advanced {{
                htmlDomId: {dom}
            }}
            componentAppearance {{
                layout: grid
                gridColumns: 4
            }}
            title {{
                column: ENAME
            }}
            subtitle {{
                column: JOB
            }}
            pagination {{
                type: scroll
            }}
        )
        """)


def sales_chart(seq, init_fn=None, title="Revenue by region"):
    init = ""
    if init_fn:
        init = "componentAdvanced {\n" + ml("initJavaScriptFunction", init_fn, "javascript", 1) + "\n}\n"
    body = textwrap.dedent(f"""\
        region sales-chart (
            name: {title}
            title: {title}
            type: chart
            layout {{
                sequence: {seq}
                slot: contentBody
            }}
            appearance {{
                template: @/standard
                templateOptions: #DEFAULT#
            }}
            advanced {{
                htmlDomId: salesChart
            }}
            chart {{
                type: line
            }}
            settings {{
                timeAxisType: enabled
            }}
        """)
    if init:
        body += textwrap.indent(init, I)
    body += textwrap.dedent("""\

            series revenue (
                name: Revenue
                execution {
                    sequence: 10
                }
                source {
                    location: localDatabase
                    type: sqlQuery
                    sqlQuery:
                        ```sql
                        select region, month_dt, revenue
                          from usx_sales
                         order by month_dt
                        ```
                }
                columnMapping {
                    seriesName: REGION
                    label: MONTH_DT
                    value: REVENUE
                }
            )

        )
        """)
    return body


def ig_column(name, ctype, heading, seq, dtype="number", pk=False, maxlen=None):
    lines = [f"column {name} (", f"{I}type: {ctype}", f"{I}heading {{", f"{I*2}heading: {heading}", f"{I}}}",
             f"{I}layout {{", f"{I*2}sequence: {seq}", f"{I}}}"]
    if maxlen:
        lines += [f"{I}validation {{", f"{I*2}maxLength: {maxlen}", f"{I}}}"]
    lines += [f"{I}source {{", f"{I*2}databaseColumn: {name}", f"{I*2}dataType: {dtype}"]
    if pk:
        lines.append(f"{I*2}primaryKey: true")
    lines += [f"{I}}}", ")"]
    return "\n".join(lines) + "\n"


def emp_grid(editable, seq):
    edit = textwrap.dedent("""\
        edit {
            enabled: true
            allowedOperations: [
                update
            ]
        }
        """) if editable else ""
    controls = ["searchCol", "searchField", "actionsMenu", "resetButton"] + (["saveButton"] if editable else [])
    cols = [
        "column APEX$ROW_SELECTOR (\n    type: rowSelector\n    layout {\n        sequence: 10\n    }\n)\n",
        ig_column("EMPNO", "displayOnly", "Emp No", 20, pk=True),
        ig_column("ENAME", "textField" if editable else "displayOnly", "Name", 30, "varchar2", maxlen=30 if editable else None),
        ig_column("JOB", "textField" if editable else "displayOnly", "Job", 40, "varchar2", maxlen=20 if editable else None),
        ig_column("SAL", "numberField" if editable else "displayOnly", "Salary", 50),
        ig_column("DEPTNO", "numberField" if editable else "displayOnly", "Dept", 60),
    ]
    head = textwrap.dedent(f"""\
        region emp-grid (
            name: Employees grid
            title: Employees grid
            type: interactiveGrid
            source {{
                location: localDatabase
                tableName: USX_EMP
            }}
            layout {{
                sequence: {seq}
                slot: contentBody
            }}
            appearance {{
                template: @/interactive-report
                templateOptions: #DEFAULT#
            }}
            advanced {{
                htmlDomId: empGrid
            }}
        """)
    head += textwrap.indent(edit, I)
    head += f"{I}pagination {{\n{I*2}type: page\n{I}}}\n"
    head += f"{I}toolbar {{\n" + arr("controls", controls, 2) + f"\n{I}}}\n"
    return head + "\n" + "\n".join(textwrap.indent(c, I) for c in cols) + "\n)\n"


# ----------------------------------------------------------------------------- pages
def page_home():
    links = "\n".join(
        f'  <li><a href="f?p=&APP_ID.:{p}:&SESSION.">{label}</a></li>' for p, label in [
            (10, "Part 2 - Messages, spinners, AJAX and refresh"),
            (20, "Part 3 - Formatting, booleans, strings, storage, tooltip"),
            (30, "Part 4 - Interactive Grid utilities"),
            (40, "Part 5 - Interactive Report row selection (26.1)"),
            (50, "Parts 6-7 - Visual Builder-style action chains"),
            (60, "Part 8 - JET chart helpers")])
    body = static_region("hero", "APEX Utility Showcase", 10, slot="breadcrumbBar", template="@/hero", title=False,
                         html="<p>One page per post of the Medium series <em>Modern Oracle APEX Utilities</em>.</p>")
    body += "\n" + static_region("version-info", "Detected APEX version", 20, html="<p>Detecting...</p>", dom_id="versionInfo")
    body += "\n" + static_region("series", "The series", 30, html=f'<ul class="t-LinksList">\n{links}\n</ul>')
    return page(1, "Home", "HOME", body, title="APEX Utility Showcase",
                js_load=strip_js_comments_header(js("page01_home.js")))


def page10():
    btns = [("btn-success", "Show success", "btnSuccess", "demoSuccess"),
            ("btn-error", "Show error", "btnError", "demoError"),
            ("btn-confirm", "Confirm", "btnConfirm", "demoConfirm"),
            ("btn-spinner", "Spinner 2s", "btnSpinner", "demoSpinner"),
            ("btn-loader", "Spinner + min-height", "btnLoader", "demoLoader"),
            ("btn-save-note", "Save note", "btnSaveNote", "demoSaveNote"),
            ("btn-save-doc", "Send long text", "btnSaveDoc", "demoSaveDoc"),
            ("btn-refresh-all", "Refresh all", "btnRefreshAll", "demoRefreshAll")]
    body = static_region("main", "Messages & AJAX", 10, dom_id="main")
    body += "\n" + item("P10_NOTE", "textarea", "Note", "main", 10)
    body += "\n" + item("P10_LONG_TEXT", "textarea", "Long text (leave empty for 4,000 generated lines)", "main", 20)
    for n, (ident, label, dom, _) in enumerate(btns):
        body += "\n" + button(ident, label, "main", 10 * (n + 1), dom, hot=(ident == "btn-refresh-all"))
    body += "\n" + emp_cards(seq=20)
    body += "\n" + sales_chart(30)
    body += "\n" + emp_grid(False, 40)
    body += "\n" + textwrap.dedent("""\
        region notes-report (
            name: Saved notes
            title: Saved notes
            type: classicReport
            source {
                location: localDatabase
                type: sqlQuery
                sqlQuery:
                    ```sql
                    select note_text, created_on, created_by
                      from usx_notes
                     order by created_on desc
                    ```
            }
            layout {
                sequence: 50
                slot: contentBody
            }
            appearance {
                template: @/standard
                templateOptions: #DEFAULT#
            }
            advanced {
                htmlDomId: notesReport
            }
            messages {
                whenNoDataFound: No notes yet. Save one above.
            }

            column NOTE_TEXT (
                reportColumnQueryId: 1
                derivedColumn: N
                heading {
                    heading: Note
                }
                layout {
                    sequence: 1
                }
            )

            column CREATED_ON (
                reportColumnQueryId: 2
                derivedColumn: N
                heading {
                    heading: Created
                }
                layout {
                    sequence: 2
                }
            )

            column CREATED_BY (
                reportColumnQueryId: 3
                derivedColumn: N
                heading {
                    heading: By
                }
                layout {
                    sequence: 3
                }
            )

        )
        """)
    body += "\n" + static_region("empty-region", "Empty region (loader demo)", 60, dom_id="emptyRegion")
    body += "\n" + static_region("hidden-region", "Hidden region", 70, dom_id="hiddenRegion",
                                 extra="serverSideCondition {\n    type: never\n}")
    body += "\n" + ajax_process("save-note", "SAVE_NOTE", "usx_demo_pkg.save_note;", 10)
    body += "\n" + ajax_process("save-doc", "SAVE_DOC", "usx_demo_pkg.save_doc;", 20)
    return page(10, "Messages and AJAX", "MESSAGES-AJAX", body,
                js_global=strip_js_comments_header(js("page10_messages_ajax.js")),
                js_load=wire([(d, f) for _, _, d, f in btns]))


def page20():
    btns = [("btn-formatting", "Formatting", "btnFormatting", "demoFormatting"),
            ("btn-booleans", "Booleans", "btnBooleans", "demoBooleans"),
            ("btn-strings", "Strings", "btnStrings", "demoStrings"),
            ("btn-template", "Named template", "btnTemplate", "demoTemplate"),
            ("btn-storage", "Storage", "btnStorage", "demoStorage"),
            ("btn-clipboard", "Copy invoice number", "btnClipboard", "demoClipboard"),
            ("btn-region-messages", "Region messages", "btnRegionMessages", "demoRegionMessages"),
            ("btn-toggle-tab", "Disable / enable tab", "btnToggleTab", "demoToggleTab")]
    body = static_region("helpers", "Everyday helpers", 10, dom_id="helpers")
    body += "\n" + item("P20_AMOUNT", "numberField", "Amount", "helpers", 10, default_static("1234567.891"))
    body += "\n" + item("P20_CURRENCY", "selectList", "Currency", "helpers", 20, lov_sql(
        "select c d, c r from (select 'USD' c from dual union all select 'EUR' from dual\n"
        "union all select 'INR' from dual union all select 'JPY' from dual)") + "\n" + default_static("USD"))
    body += "\n" + item("P20_IS_ACTIVE", "switch", "KING is active (BOOLEAN column)", "helpers", 30,
                        source_sql("select is_active from usx_emp where empno = 7839", "boolean"))
    body += "\n" + item("P20_IS_MANAGER", "switch", "KING is a manager (Y/N column)", "helpers", 40,
                        "settings {\n    useDefaults: false\n    onValue: Y\n    offValue: N\n}\n"
                        + source_sql("select is_manager from usx_emp where empno = 7839"))
    body += "\n" + item("P20_INITIALS", "textField", "Initials for the avatar", "helpers", 50, default_static("SJ"))
    body += "\n" + item("P20_INVOICE_NO", "textField", "Invoice number", "helpers", 60,
                        "source {\n    type: staticValue\n    staticValue: INV-1042\n}")
    body += "\n" + item("P20_SEARCH", "textField", "Search as you type (debounced)", "helpers", 70)
    for n, (ident, label, dom, _) in enumerate(btns):
        body += "\n" + button(ident, label, "helpers", 10 * (n + 1), dom)
    body += "\n" + static_region("output", "Output", 20, dom_id="output")
    body += "\n" + static_region("avatar-slot", "Named template (26.1)", 30, dom_id="avatarSlot")
    body += "\n" + static_region("sales-widget", "Region messages", 40, dom_id="salesWidget",
                                 html='<div style="min-height:160px"></div>')
    body += "\n" + static_region("products", "Tooltip (hover the items)", 50, html=
        '<ul id="productList">\n'
        '  <li data-description="Ledger close checklist, 40 steps">Close Kit</li>\n'
        '  <li data-description="&lt;b&gt;Not bold&lt;/b&gt; - tooltips render text">Escaping test</li>\n'
        '</ul>')
    body += "\n" + textwrap.dedent("""\
        region tabs (
            name: Tabs
            type: regionDisplaySelector
            layout {
                sequence: 60
                slot: contentBody
            }
            appearance {
                template: @/blank-with-attributes
                templateOptions: #DEFAULT#
            }
        )
        """)
    for n, (ident, name, dom) in enumerate([("tab-one", "Tab one", "tabOne"), ("tab-two", "Tab two", "tabTwo")]):
        body += "\n" + static_region(ident, name, 70 + n * 10, html=f"<p>{name} content.</p>", dom_id=dom,
                                     extra="advanced {\n    regionDisplaySelector: true\n}")
    # merge the duplicate advanced groups produced above (htmlDomId + regionDisplaySelector)
    body = re.sub(r"(    advanced \{\n        htmlDomId: (tabOne|tabTwo)\n)    \}\n    advanced \{\n", r"\1", body)
    load = wire([(d, f) for _, _, d, f in btns]) + "\ninitTooltips();\ninitSearch();"
    return page(20, "Everyday helpers", "EVERYDAY-HELPERS", body,
                js_global=strip_js_comments_header(js("page20_helpers.js")), js_load=load)


def page30():
    btns = [("btn-selected-ids", "Selected ids", "btnSelectedIds", "demoSelectedIds"),
            ("btn-set-selection", "Select KING and JONES", "btnSetSelection", "demoSetSelection"),
            ("btn-clear-selection", "Clear selection", "btnClearSelection", "demoClearSelection"),
            ("btn-ranges", "Show ranges", "btnRanges", "demoRanges"),
            ("btn-page-ids", "Current page ids", "btnPageIds", "demoPageIds"),
            ("btn-all-ids", "All ids", "btnAllIds", "demoAllIds"),
            ("btn-raise", "Give 5% raise", "btnRaise", "demoRaise"),
            ("btn-refresh-changed", "Re-fetch edited rows", "btnRefreshChanged", "demoRefreshChanged")]
    body = static_region("controls", "Interactive Grid utilities", 10, dom_id="controls")
    body += "\n" + item("P30_SELECTED_IDS", "textField", "Selected ids", "controls", 10)
    body += "\n" + item("P30_SELECTED_COUNT", "displayOnly", "Rows selected", "controls", 20)
    body += "\n" + item("P30_CURRENCY", "selectList", "Salary heading currency", "controls", 30, lov_sql(
        "select c d, c r from (select 'USD' c from dual union all select 'EUR' from dual)") + "\n" + default_static("USD"))
    body += "\n" + item("P30_DEPT_FILTER", "selectList", "Filter department (undocumented IG API)", "controls", 40,
                        lov_sql("select dname d, deptno r from usx_dept order by dname", null_value=True))
    for n, (ident, label, dom, _) in enumerate(btns):
        body += "\n" + button(ident, label, "controls", 10 * (n + 1), dom, hot=(ident == "btn-raise"))
    body += "\n" + emp_grid(True, 20)
    body += "\n" + textwrap.dedent("""\
        process save-grid (
            name: USX_EMP - Save Interactive Grid Data
            type: interactiveGridAutoRowProcessing
            editableRegion: @emp-grid
            execution {
                sequence: 10
            }
        )
        """)
    load = (wire([(d, f) for _, _, d, f in btns]) + "\n"
            'apex.jQuery("#P30_CURRENCY").on("change", demoHeading);\n'
            'apex.jQuery("#P30_DEPT_FILTER").on("change", demoFilter);\n'
            "initPage30();")
    return page(30, "Interactive Grid", "INTERACTIVE-GRID", body,
                js_global=strip_js_comments_header(js("page30_interactive_grid.js")), js_load=load)


def page40():
    btns = [("process-selected", "Give 5% raise", "processSelected", "raiseSelected"),
            ("btn-select-two", "Select 7839 and 7566", "btnSelectTwo", "demoSetSelection"),
            ("btn-select-all", "Select all", "btnSelectAll", "demoSelectAll"),
            ("btn-clear", "Clear", "btnClear", "demoClear"),
            ("btn-info", "Where am I?", "btnInfo", "demoInfo")]
    body = static_region("controls", "Interactive Report row selection (26.1)", 10, dom_id="controls")
    body += "\n" + item("P40_SELECTED", "hidden", "", "controls", 10)
    body += "\n" + item("P40_SELECTED_COUNT", "displayOnly", "Rows selected", "controls", 20)
    for n, (ident, label, dom, _) in enumerate(btns):
        body += "\n" + button(ident, label, "controls", 10 * (n + 1), dom, hot=(ident == "process-selected"))

    def ir_col(name, heading, seq, alias, dtype="number", pk=False):
        lines = [f"column {name} (", f"{I}type: plainText", f"{I}heading {{", f"{I*2}heading: {heading}", f"{I}}}",
                 f"{I}layout {{", f"{I*2}sequence: {seq}", f"{I}}}", f"{I}source {{", f"{I*2}dataType: {dtype}"]
        if pk:
            lines.append(f"{I*2}primaryKey: true")
        lines += [f"{I}}}", f"{I}advanced {{", f"{I*2}endUserAlias: {alias}", f"{I}}}", ")"]
        return "\n".join(lines) + "\n"

    cols = [textwrap.dedent("""\
        column APEX$ROW_SELECTOR (
            type: rowSelector
            heading {
                heading: Select
            }
            layout {
                sequence: 0
            }
            rowSelection {
                enableMultiSelect: true
                showSelectAll: true
                hideControl: false
                currentSelectionPageItem: P40_SELECTED
            }
        )
        """),
        ir_col("EMPNO", "Emp No", 1, "A", pk=True), ir_col("ENAME", "Name", 2, "B", "varchar2"),
        ir_col("JOB", "Job", 3, "C", "varchar2"), ir_col("SAL", "Salary", 4, "D"), ir_col("DEPTNO", "Dept", 5, "E")]
    saved = textwrap.dedent("""\
        savedReport primary (
            visibility: primaryDefault
            view {
                rowsPerPage: 10
            }

            displayColumn ENAME (
                sequence: 1
            )

            displayColumn JOB (
                sequence: 2
            )

            displayColumn SAL (
                sequence: 3
            )

            displayColumn DEPTNO (
                sequence: 4
            )

        )
        """)
    ir = textwrap.dedent("""\
        region emp-ir (
            name: Employees report
            title: Employees report
            type: interactiveReport
            source {
                location: localDatabase
                type: sqlQuery
                sqlQuery:
                    ```sql
                    select empno, ename, job, sal, deptno
                      from usx_emp
                    ```
            }
            layout {
                sequence: 20
                slot: contentBody
            }
            appearance {
                template: @/interactive-report
                templateOptions: #DEFAULT#
            }
            advanced {
                htmlDomId: empIR
            }
            link {
                linkColumn: exclude
            }
            pagination {
                type: rowRangesXToYOfZ
            }
        """)
    ir += "\n" + "\n".join(textwrap.indent(c, I) for c in cols) + "\n" + textwrap.indent(saved, I) + "\n)\n"
    body += "\n" + ir
    load = wire([(d, f) for _, _, d, f in btns]) + "\ninitPage40();"
    return page(40, "IR row selection", "IR-ROW-SELECTION", body,
                js_global=strip_js_comments_header(js("page40_ir_selection.js")), js_load=load)


def page50():
    body = static_region("editor", "Employee editor (VB-style chains)", 10, dom_id="editor")
    body += "\n" + item("P50_EMPNO", "selectList", "Employee", "editor", 10,
                        lov_sql("select ename d, empno r from usx_emp order by 1") + "\n" + default_static("7839"))
    body += "\n" + item("P50_ENAME", "textField", "Name", "editor", 20)
    body += "\n" + item("P50_JOB", "textField", "Job", "editor", 30)
    body += "\n" + item("P50_SAL", "numberField", "Salary", "editor", 40)
    for n, (ident, label, dom) in enumerate([("load-btn", "Reload", "loadBtn"), ("save-btn", "Save via callRest", "saveBtn"),
                                             ("open-btn", "Open detail (navigateToPage)", "openBtn")]):
        body += "\n" + button(ident, label, "editor", 10 * (n + 1), dom, hot=(ident == "save-btn"))
    body += "\n" + emp_cards(seq=20)
    return page(50, "VB-style chains", "VB-CHAINS", body, js_files="#APP_FILES#vbcs/vbUtils.js",
                js_load=strip_js_comments_header(js("page50_vbcs_chains.js")))


def page51():
    body = static_region("detail", "Employee detail", 10, dom_id="detail",
                         html="<p>This page requires a URL checksum. You got here through "
                              "<code>Actions.navigateToPage</code>, which asked the server for the URL.</p>")
    body += "\n" + item("P51_EMPNO", "displayOnly", "Employee number", "detail", 10)
    return page(51, "Employee detail", "EMPLOYEE-DETAIL", body, access="argumentsMustHaveChecksum")


def page60():
    init = js("page60_chart_init.js")
    fn = init[init.index("function (options)"):]
    fn = fn[:fn.index("\n}\n") + 2]
    body = static_region("budget", "Chart settings", 10, dom_id="budget")
    body += "\n" + item("P60_BUDGET", "numberField", "Budget reference line", "budget", 10, default_static("1000000"))
    body += "\n" + sales_chart(20, init_fn=fn)
    return page(60, "JET charts", "JET-CHARTS", body, js_files="#APP_FILES#jet/apexJetUtils.js",
                js_load='apex.jQuery("#P60_BUDGET").on("change", () => apex.region("salesChart").refresh());')


# ----------------------------------------------------------------------------- shared components
def navigation_menu():
    entries = [("home", "Home", "fa-home", 1), ("messages-ajax", "Messages & AJAX", "fa-comment-o", 10),
               ("everyday-helpers", "Everyday helpers", "fa-wrench", 20), ("interactive-grid", "Interactive Grid", "fa-table", 30),
               ("ir-row-selection", "IR row selection", "fa-check-square-o", 40), ("vb-chains", "VB-style chains", "fa-chain", 50),
               ("jet-charts", "JET charts", "fa-line-chart", 60)]
    out = ["list navigation-menu (", f"{I}name: Navigation Menu", ""]
    for n, (ident, label, icon, pg) in enumerate(entries):
        out.append(textwrap.indent(textwrap.dedent(f"""\
            entry {ident} (
                label: {label}
                icon {{
                    imageIconCssClasses: {icon}
                }}
                layout {{
                    sequence: {(n + 1) * 10}
                }}
                link {{
                    target: {{
                        page: {pg}
                    }}
                }}
            )
            """), I))
    out.append(")\n")
    return "\n".join(out)


def app_processes():
    procs = [("vb-rest-proxy", "VB_REST_PROXY", "vb_compat_pkg.ajax_rest_proxy;", 10),
             ("vb-get-url", "VB_GET_URL", "vb_compat_pkg.ajax_get_url;", 20),
             ("raise-salary", "RAISE_SALARY", "usx_demo_pkg.raise_salary;", 30)]
    out = []
    for ident, name, plsql, seq in procs:
        out.append("\n".join([
            f"appProcess {ident} (", f"{I}name: {name}", f"{I}type: executeCode",
            f"{I}source {{", f"{I*2}location: localDatabase", f"{I*2}language: plsql", ml("plsqlCode", plsql, "plsql", 2), f"{I}}}",
            f"{I}execution {{", f"{I*2}sequence: {seq}", f"{I*2}point: ajaxCallback", f"{I}}}",
            f"{I}security {{", f"{I*2}authorizationScheme: mustNotBePublicUser", f"{I}}}", ")", ""]))
    return "\n".join(out)


STATIC = [  # (served name, source path, mime)
    ("apexUtils.js", "apex-26/apexUtils.js", "text/javascript"),
    ("apexUtils.css", "apex-26/apexUtils.css", "text/css"),
    ("igUtils.js", "apex-26/igUtils.js", "text/javascript"),
    ("irUtils.js", "apex-26/irUtils.js", "text/javascript"),
    ("vbcs/vbUtils.js", "apex-26/vbcs/vbUtils.js", "text/javascript"),
    ("jet/apexJetUtils.js", "apex-26/jet/apexJetUtils.js", "text/javascript"),
]

INSTALL = [  # (identifier, name, file)
    ("tables", "Tables", "demo-app/install/01_tables.sql"),
    ("seed-data", "Seed data", "demo-app/install/02_seed.sql"),
    ("ords-module", "ORDS module, privilege and OAuth client", "demo-app/install/03_ords_module.sql"),
    ("demo-package", "USX_DEMO_PKG", "demo-app/install/04_demo_pkg.sql"),
    ("vb-compat", "VB_REST_ENDPOINTS and VB_COMPAT_PKG", "apex-26/vbcs/vb_compat_pkg.sql"),
    ("vb-endpoints", "VB endpoint rows", "demo-app/install/05_vb_endpoints.sql"),
]


def supporting_objects():
    uninstall = (REPO / "demo-app/install/uninstall.sql").read_text()
    uninstall = "\n".join(l for l in uninstall.splitlines() if not l.lower().startswith("set "))
    so = "\n".join([
        "supportingObject (",
        f"{I}installationMessages {{",
        f"{I*2}welcome: Installs the USX demo tables, seed data, packages, ORDS module and VB endpoint allowlist.",
        f"{I*2}installSuccess: Objects installed. Create the Web Credential USX_DEMO_ORDS from the OAuth client in USER_ORDS_CLIENTS.",
        f"{I}}}",
        f"{I}deinstall {{", ml("script", uninstall, "sql", 2), f"{I}}}",
        f"{I}advanced {{", f"{I*2}includeInAppExport: autoInstall", f"{I}}}",
        ")", ""])
    scripts = []
    for n, (ident, name, path) in enumerate(INSTALL):
        sql = (REPO / path).read_text()
        scripts.append("\n".join([
            f"installScript {ident} (", f"{I}name: {name}", f"{I}script {{", ml("content", sql, "sql", 2), f"{I}}}",
            f"{I}execution {{", f"{I*2}sequence: {(n + 1) * 10}", f"{I}}}", ")", ""]))
    return so, "\n".join(scripts)


# ----------------------------------------------------------------------------- build
def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(TEMPLATE / "app", OUT)

    app = (OUT / "application.apx").read_text()
    app = app.replace("app EXAMPLE-0 (", "app APEX-UTILITY-SHOWCASE (")
    app = re.sub(r"(: )example-0$", r"\1APEX Utility Showcase", app, flags=re.M)
    app = app.replace("    userInterface {", "\n".join([
        "    javaScript {", arr("fileUrls", ["#APP_FILES#apexUtils.js", "#APP_FILES#igUtils.js", "#APP_FILES#irUtils.js"], 2), "    }",
        "    css {", "        fileUrls: #APP_FILES#apexUtils.css", "    }",
        "    userInterface {"]), 1)
    (OUT / "application.apx").write_text(app)
    for f in ["pages/p09999-login.apx", "pages/p00001-home.apx"]:
        p = OUT / f
        # display values only; identifiers (region example-0, @example-0) stay as they are
        p.write_text(re.sub(r"^(\s*(?:name|title): )example-0", r"\1APEX Utility Showcase", p.read_text(), flags=re.M))

    pages = {"p00001-home.apx": page_home(), "p00010-messages-and-ajax.apx": page10(),
             "p00020-everyday-helpers.apx": page20(), "p00030-interactive-grid.apx": page30(),
             "p00040-ir-row-selection.apx": page40(), "p00050-vb-style-chains.apx": page50(),
             "p00051-employee-detail.apx": page51(), "p00060-jet-charts.apx": page60()}
    for name, text in pages.items():
        (OUT / "pages" / name).write_text(text)

    sc = OUT / "shared-components"
    (sc / "lists/navigation-menu.apx").write_text(navigation_menu())
    (sc / "app-processes.apx").write_text(app_processes())
    files = (sc / "static-files.apx").read_text().rstrip() + "\n"
    for served, src, mime in STATIC:
        dest = sc / "static-files" / served
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO / src, dest)
        files += f'\nfile "{served}" (\n{I}mimeType: {mime}\n{I}charSet: utf-8\n)\n'
    (sc / "static-files.apx").write_text(files)

    so, scripts = supporting_objects()
    (OUT / "supporting-objects/supporting-objects.apx").write_text(so)
    (OUT / "supporting-objects/install-scripts.apx").write_text(scripts)
    print(f"wrote {OUT.relative_to(REPO)}: {sum(1 for _ in OUT.rglob('*.apx'))} .apx files")


if __name__ == "__main__":
    main()
