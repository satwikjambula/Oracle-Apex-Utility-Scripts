// Page 30 — Interactive Grid (Part 4)
// Editable IG on USX_EMP, Static ID "empGrid", primary key EMPNO.
// Page > JavaScript > Function and Global Variable Declaration;
// Execute when Page Loads: initPage30();

const { utils } = apex.custom.util.publicFunctions;
const ig = apex.custom.igUtil;

function initPage30() {
  // Live count of selected rows into P30_SELECTED_COUNT (Display Only)
  ig.onSelectionChange("empGrid", (records) => {
    apex.item("P30_SELECTED_COUNT").setValue(records.length);
  });
}

// Button "Selected ids" — puts "7839:7698" into P30_SELECTED_IDS
function demoSelectedIds() {
  apex.item("P30_SELECTED_IDS").setValue(ig.getSelectedRecordIdsString("empGrid"));
  utils.alertMessages("S", `Selected salaries: ${ig.getSelectedColumnValues("empGrid", "SAL").join(", ") || "none"}`);
}

// Button "Select KING and JONES"
function demoSetSelection() {
  ig.setSelectedRecordIds("empGrid", ["7839", "7566"]);
}

// Button "Clear selection"
function demoClearSelection() {
  ig.setSelectedRecordIds("empGrid", []);
}

// Button "Show ranges" — turn on Actions > Selection > Cell Selection first,
// then select two separate blocks of cells (26.1+).
function demoRanges() {
  const ranges = ig.getSelectedRanges("empGrid");
  utils.alertMessages("S", `${ranges.length} cell range(s) selected`);
}

// Button "Current page ids" / "All ids"
function demoPageIds() {
  utils.alertMessages("S", `Rendered rows: ${ig.getCurrentPageRecordIdsString("empGrid")}`);
}
async function demoAllIds() {
  const ids = await ig.getAllRecordIdsArray("empGrid");
  utils.alertMessages("S", `All ${ids.length} employee ids fetched`);
}

// Button "Give 5% raise" — application process RAISE_SALARY (usx_demo_pkg.raise_salary)
async function demoRaise() {
  if (!ig.checkRowsAreSelected("empGrid")) {
    utils.alertMessages("E", "Select at least one employee");
    return;
  }
  try {
    const res = await utils.server.process("RAISE_SALARY", {
      x01: ig.getSelectedRecordIdsString("empGrid"),
      x02: 5
    });
    ig.refreshSelectedRecords("empGrid");   // salaries update in place, selection kept
    utils.alertMessages("S", res.message);
  } catch (e) {
    utils.alertMessages("E", e.message);
  }
}

// Button "Re-fetch edited rows" — edit a salary, don't save, click this to undo from server
function demoRefreshChanged() {
  ig.refreshChangedRecords("empGrid");
}

// Select List P30_CURRENCY (USD / EUR) — Dynamic Action on Change:
function demoHeading() {
  ig.changeColumnName("empGrid", "SAL", `Salary (${apex.item("P30_CURRENCY").getValue()})`);
}

// Select List P30_DEPT_FILTER (LOV on USX_DEPT) — Dynamic Action on Change.
// Uses undocumented IG methods: see the warning in igUtils.js and Part 4.
function demoFilter() {
  ig.setIGFilters("empGrid", ["DEPTNO"], [apex.item("P30_DEPT_FILTER").getValue()]);
}
