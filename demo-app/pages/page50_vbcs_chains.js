// Page 50 — Visual Builder-style action chains (Parts 6 and 7)
// Needs: vbcs/vbUtils.js loaded, application processes VB_REST_PROXY and VB_GET_URL,
// endpoints demo/getEmployee and demo/updateEmployee (install/05_vb_endpoints.sql),
// Web Credential USX_DEMO_ORDS.
//
// Items: P50_EMPNO (Select List on USX_EMP), P50_ENAME, P50_JOB, P50_SAL (Number)
// Region: Cards on USX_EMP, Static ID "empCards"
// Buttons: Static IDs loadBtn, saveBtn, openBtn
// Page > JavaScript > Execute when Page Loads: this whole file.

(function () {
  const vb = apex.custom.vb;
  const { Actions } = vb;

  // --- Variables -----------------------------------------------------------
  vb.definePageVariables({
    empId:    { type: "number", item: "P50_EMPNO" },
    employee: { type: "object", defaultValue: {} },
    saving:   { type: "boolean", defaultValue: false, trackDirty: false }
  });

  // Keep the form items in step with $page.variables.employee
  vb.$page.onChange(({ name, value }) => {
    if (name !== "employee") return;
    apex.item("P50_ENAME").setValue(value.ename ?? "", null, true);
    apex.item("P50_JOB").setValue(value.job ?? "", null, true);
    apex.item("P50_SAL").setValue(value.sal ?? "", null, true);
  });

  // --- Chains --------------------------------------------------------------
  vb.defineChain("loadEmployee", async (context) => {
    const { $variables } = context;
    if (!$variables.empId) return;
    const res = await Actions.callRest(context, {
      endpoint: "demo/getEmployee",
      uriParams: { empno: $variables.empId }
    });
    if (!res.ok) {
      await Actions.fireNotificationEvent(context, { summary: "Employee not found", message: `HTTP ${res.status}`, type: "error" });
      return;
    }
    context.$variables.employee = res.body;
    await Actions.resetDirtyDataStatus(context);
  });

  vb.defineChain("saveEmployee", async (context) => {
    const { $variables } = context;
    context.$variables.saving = true;
    try {
      // Read the whole form FIRST: each assignment below fires the onChange
      // listener above, which writes the variable back into the items.
      const form = { ename: $v("P50_ENAME"), job: $v("P50_JOB"), sal: Number($v("P50_SAL")) };
      await Actions.assignVariable(context, { variable: "$page.variables.employee.ename", value: form.ename });
      await Actions.assignVariable(context, { variable: "$page.variables.employee.job", value: form.job });
      await Actions.assignVariable(context, { variable: "$page.variables.employee.sal", value: form.sal });

      const res = await Actions.callRest(context, {
        endpoint: "demo/updateEmployee",
        uriParams: { empno: $variables.empId },
        body: context.$page.get("employee")
      });
      if (!res.ok) {
        await Actions.fireNotificationEvent(context, { summary: "Save failed", message: `HTTP ${res.status}`, type: "error" });
        return;
      }
      await Actions.fireNotificationEvent(context, { summary: "Saved", message: `Employee ${$variables.empId}`, type: "confirmation", displayMode: "transient" });
      await Actions.fireEvent(context, { event: "employeeSaved", payload: { empno: $variables.empId } });
    } finally {
      context.$variables.saving = false;
    }
  });

  vb.defineChain("refreshEmployees", async (context) => {
    await Actions.fireDataProviderEvent(context, { target: "empCards", refresh: null });
  });

  vb.defineChain("openDetail", async (context) => {
    // Page 51 has Page Access Protection = Arguments Must Have Checksum.
    // The URL comes from apex_page.get_url, so the checksum is valid.
    await Actions.navigateToPage(context, { page: 51, params: { P51_EMPNO: context.$variables.empId } });
  });

  // --- Listeners -----------------------------------------------------------
  vb.on("employeeSaved", "refreshEmployees");
  vb.bind("#loadBtn", "click", "loadEmployee");
  vb.bind("#saveBtn", "click", "saveEmployee");
  vb.bind("#openBtn", "click", "openDetail");
  vb.bind("#P50_EMPNO", "change", "loadEmployee");
  vb.onPageEnter("loadEmployee");
  vb.warnOnDirtyExit();
})();
