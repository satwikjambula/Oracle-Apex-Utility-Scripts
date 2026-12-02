// Page 10 — Messages, spinners, AJAX, refresh (Part 2)
// Page > JavaScript > Function and Global Variable Declaration.
// Each button: Behavior > Action = Defined by Dynamic Action, with a DA
// "Execute JavaScript Code" calling the function named in the comment.

const { utils } = apex.custom.util.publicFunctions;

// Button "Show success" (Static ID btnSuccess)
function demoSuccess() {
  utils.alertMessages("S", "Invoice 1042 saved");
}

// Button "Show error" (btnError)
function demoError() {
  utils.alertMessages("E", "Amount must be greater than zero");
}

// Button "Confirm" (btnConfirm)
async function demoConfirm() {
  const ok = await utils.confirm("Delete 3 selected invoices?");
  utils.alertMessages("S", ok ? "You clicked OK" : "You cancelled");
}

// Button "Spinner for 2 seconds" (btnSpinner) — region Static ID "empCards"
async function demoSpinner() {
  utils.showSpinner("#empCards", {
    ariaProcessingStarted: "Loading employees",
    ariaProcessed: "Employees loaded"
  });
  await new Promise((r) => setTimeout(r, 2000));
  utils.removeSpinner("#empCards");
}

// Button "Spinner with min-height" (btnLoader) — empty region Static ID "emptyRegion"
async function demoLoader() {
  utils.loader.start("#emptyRegion", true);
  await new Promise((r) => setTimeout(r, 2000));
  utils.loader.stop("#emptyRegion", true);
}

// Button "Save note" (btnSaveNote) — item P10_NOTE, page process SAVE_NOTE (AJAX Callback)
async function demoSaveNote() {
  utils.showSpinner("#main");
  try {
    const res = await utils.server.process("SAVE_NOTE", { x01: apex.item("P10_NOTE").getValue() });
    await utils.refreshRegions(["notesReport"]);
    apex.item("P10_NOTE").setValue("");
    utils.alertMessages("S", res.message);
  } catch (e) {
    utils.alertMessages("E", e.message);
  } finally {
    utils.removeSpinner("#main");
  }
}

// Button "Send long text" (btnSaveDoc) — Textarea P10_LONG_TEXT, page process SAVE_DOC
async function demoSaveDoc() {
  const text = apex.item("P10_LONG_TEXT").getValue() || "line 1\nline 2\n".repeat(2000);
  try {
    const res = await utils.server.process("SAVE_DOC", { f01: utils.server.chunk(text) });
    utils.alertMessages("S", res.message);
  } catch (e) {
    utils.alertMessages("E", e.message);
  }
}

// Button "Refresh all" (btnRefreshAll). On 26.2, watch the network tab:
// Cards + Chart + IG are refreshed in ONE request. "hiddenRegion" has a
// server-side condition of Never, so it isn't on the page and is skipped.
async function demoRefreshAll() {
  await utils.refreshRegions(["empCards", "salesChart", "empGrid", "hiddenRegion"]);
  utils.alertMessages("S", "Dashboard refreshed");
}
