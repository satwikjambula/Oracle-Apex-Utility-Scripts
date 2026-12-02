// Page 40 — Interactive Report row selection (Part 5, APEX 26.1+)
// IR on USX_EMP, Static ID "empIR", primary key EMPNO.
// Row Selector column: Enable Multi Select = On, Show Select All = On,
// Current Selection Page Item = P40_SELECTED.
// Page > JavaScript > Function and Global Variable Declaration;
// Execute when Page Loads: initPage40();

const { utils } = apex.custom.util.publicFunctions;
const ir = apex.custom.irUtil;

function initPage40() {
  const $btn = apex.jQuery("#processSelected");   // button "Give 5% raise", Static ID processSelected
  $btn.prop("disabled", true);
  ir.onSelectionChange("empIR", (values) => {
    apex.item("P40_SELECTED_COUNT").setValue(values.length);
    $btn.prop("disabled", values.length === 0);
  });
}

// Button "Give 5% raise" — application process RAISE_SALARY
async function raiseSelected() {
  const ids = ir.getSelectedValuesString("empIR");
  if (!ids) return utils.alertMessages("E", "Select at least one employee");
  if (!(await utils.confirm(`Give a 5% raise to ${ir.getSelectedValues("empIR").length} employees?`))) return;
  try {
    const res = await utils.server.process("RAISE_SALARY", { x01: ids, x02: 5 });
    ir.refresh("empIR");
    ir.clearSelection("empIR");
    utils.alertMessages("S", res.message);
  } catch (e) {
    utils.alertMessages("E", e.message);
  }
}

// Button "Select 7839 and 7566"
function demoSetSelection() {
  const n = ir.setSelectedValues("empIR", [7839, 7566]);
  utils.alertMessages("S", `${n} row(s) selected`);
}

// Button "Select all" / "Clear"
function demoSelectAll() { ir.selectAll("empIR"); }
function demoClear() { ir.clearSelection("empIR"); }

// Button "Where am I?"
function demoInfo() {
  utils.alertMessages("S",
    `View: ${ir.getViewName("empIR")}, focused row: ${ir.getCurrentRowValue("empIR") || "none"}, ` +
    `item P40_SELECTED = "${apex.item("P40_SELECTED").getValue()}"`);
}
