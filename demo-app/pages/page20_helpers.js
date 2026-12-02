// Page 20 — Formatting, booleans, strings, templates, storage, clipboard, tooltip (Part 3)
// Page > JavaScript > Function and Global Variable Declaration
// Output goes to a Static Content region, Static ID "output", via show().

const { utils } = apex.custom.util.publicFunctions;

// Writes "label → value" lines as text (never HTML) into #output
function show(label, value) {
  const text = typeof value === "string" ? value : JSON.stringify(value);
  $("<div>", { class: "u-pullLeft", text: `${label} → ${text}` })
    .css("width", "100%")
    .appendTo("#output .t-Region-body");
}
function clearOutput() { $("#output .t-Region-body").empty(); }

// Button "Formatting" — items P20_AMOUNT (Number), P20_CURRENCY (Select List: USD, EUR, INR, JPY)
function demoFormatting() {
  clearOutput();
  const n = Number(apex.item("P20_AMOUNT").getValue() || 1234567.891);
  const cur = apex.item("P20_CURRENCY").getValue() || "USD";
  show("formatMoney(n)", utils.formatMoney(n));
  show("formatMoney(n, 2, ',', '.')", utils.formatMoney(n, 2, ",", "."));
  show(`formatCurrency(n, "${cur}")`, utils.formatCurrency(n, cur));
  show("compact", utils.formatCurrency(n, cur, { notation: "compact" }));
  show("decimal / group separator", `${utils.getDecimalSeparator()} / ${utils.getGroupSeparator()}`);
  show('parseISOTimeString("2026-01-02T03:04:05")', utils.parseISOTimeString("2026-01-02T03:04:05").toISOString());
  show("getNowUTC()", utils.getNowUTC());
}

// Button "Booleans" — P20_IS_ACTIVE (Switch, source column USX_EMP.IS_ACTIVE, BOOLEAN)
//                     P20_IS_MANAGER (Switch, On value Y / Off value N)
function demoBooleans() {
  clearOutput();
  show("raw P20_IS_ACTIVE getValue()", apex.item("P20_IS_ACTIVE").getValue());
  show("raw P20_IS_MANAGER getValue()", apex.item("P20_IS_MANAGER").getValue());
  show("getBooleanItem(P20_IS_ACTIVE)", utils.getBooleanItem("P20_IS_ACTIVE"));
  show("getBooleanItem(P20_IS_MANAGER)", utils.getBooleanItem("P20_IS_MANAGER"));
  // Flip both with the same call; each item gets the value type it expects
  utils.setBooleanItem("P20_IS_ACTIVE", !utils.getBooleanItem("P20_IS_ACTIVE"));
  utils.setBooleanItem("P20_IS_MANAGER", !utils.getBooleanItem("P20_IS_MANAGER"));
  show("after flip, raw values",
    [apex.item("P20_IS_ACTIVE").getValue(), apex.item("P20_IS_MANAGER").getValue()]);
}

// Button "Strings"
function demoStrings() {
  clearOutput();
  show("escapeHTML", utils.escapeHTML("<img src=x onerror=alert(1)>"));
  show("removeHTML", utils.removeHTML("<b>Hi</b> there<script>alert(1)</script>"));
  show("cutString(…, 12)", utils.cutString("Quarterly accruals report", 12));
  show('getStrByteLength("é")', utils.getStrByteLength("é"));
  show("isStringJSON", utils.isStringJSON('{"a":1}'));
  show("numPad(7, 3)", utils.numPad(7, 3));
  show("convertJSON2LowerCase", utils.convertJSON2LowerCase({ EMPNO: 1, DEPT: { DNAME: "SALES" } }));
  show("groupObjectArray keys", Object.keys(utils.groupObjectArray(
    [{ DEPTNO: 10 }, { DEPTNO: 20 }, { DEPTNO: 10 }], "DEPTNO")).map((k) => k.replace(/\u200b/g, "")));
  show("jsonSafeExtend (bad JSON)", utils.jsonSafeExtend({ pageSize: 25 }, "{not json"));
}

// Button "Named template" (26.1+) — item P20_INITIALS, empty Static Content region "avatarSlot"
function demoTemplate() {
  $("#avatarSlot .t-Region-body").empty();
  try {
    const html = utils.applyNamedTemplate("THEME$AVATAR", {
      args: {
        TYPE: "INITIALS",
        INITIALS: "{if P20_INITIALS/}&P20_INITIALS.{else/}N/A{endif/}"
      }
    });
    $("#avatarSlot .t-Region-body").append(html);
  } catch (e) {
    utils.alertMessages("E", e.message);
  }
}

// Button "Storage"
function demoStorage() {
  clearOutput();
  show("set session", utils.localStorage.set("lastTab", "orders"));
  show("set permanent", utils.localStorage.set("theme", "dark", "permanent"));
  show("get session", utils.localStorage.get("lastTab"));
  show("get permanent", utils.localStorage.get("theme", "permanent"));
  utils.localStorage.remove("lastTab");
  show("after remove", utils.localStorage.get("lastTab"));
}

// Button "Copy invoice number" — Display Only item P20_INVOICE_NO (default INV-1042)
async function demoClipboard() {
  const ok = await utils.copy2Clipboard("#P20_INVOICE_NO");
  utils.alertMessages(ok ? "S" : "E", ok ? "Copied to clipboard" : "Clipboard blocked (needs HTTPS)");
}

// Button "Region messages" — region Static ID "salesWidget"
function demoRegionMessages() {
  utils.printDOMMessage.hide("#salesWidget");
  utils.noDataMessage.show("#salesWidget", "No sales in this period");
  setTimeout(() => {
    utils.printDOMMessage.hide("#salesWidget");
    utils.errorMessage.show("#salesWidget", "Sales data is unavailable right now");
  }, 2000);
}

// Button "Disable tab" — Region Display Selector over regions "tabOne" / "tabTwo"
function demoToggleTab() {
  const sel = '.apex-rds a[href="#tabTwo"]';
  if ($(sel).attr("aria-disabled") === "true") utils.enableRdsTab(sel);
  else utils.disableRdsTab(sel);
}

// Tooltip: Static Content region "Products" with this HTML in its source:
//   <ul id="productList">
//     <li data-description="Ledger close checklist, 40 steps">Close Kit</li>
//     <li data-description="<b>Not bold</b> — tooltips render text">Escaping test</li>
//   </ul>
// Wired up on page load (Execute when Page Loads): initTooltips();
function initTooltips() {
  $("#productList")
    .on("mouseenter", "li", function (e) {
      utils.tooltip.show(this.dataset.description);
      utils.tooltip.setPosition(e);
    })
    .on("mousemove", "li", utils.tooltip.setPosition)
    .on("mouseleave", "li", utils.tooltip.hide);
}

// Search-as-you-type: item P20_SEARCH, Execute when Page Loads: initSearch();
function initSearch() {
  $("#P20_SEARCH").on("input", utils.debounce(() => {
    show("debounced search", apex.item("P20_SEARCH").getValue());
  }, 300));
}
