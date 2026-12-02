// Smoke test: the demo app's page 50 script runs its VB-style chains end to end
// against a mocked apex namespace (proxy replies stand in for ORDS).
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { src, makeWindow } = require("./harness");

test("page 50: load on enter, save, event -> region refresh, navigate with server URL", async () => {
  const items = { P50_EMPNO: "7839", P50_ENAME: "", P50_JOB: "", P50_SAL: "" };
  let refreshed = 0;
  const regions = { empCards: { widget: () => null, refresh: () => { refreshed++; } } };
  const env = makeWindow({ items, regions });
  const { w } = env;
  const calls = [];
  const replies = {
    VB_REST_PROXY: (d) => d.x01 === "demo/getEmployee"
      ? { ok: true, status: 200, body: JSON.stringify({ empno: 7839, ename: "KING", job: "PRESIDENT", sal: 5000 }) }
      : { ok: true, status: 200, body: "{\"updated\":1}" },
    VB_GET_URL: { url: "/ords/r/usx/showcase/detail?p51_empno=7839&cs=abc" }
  };
  w.apex.server.process = (name, data) => { calls.push({ name, data }); const r = replies[name]; return Promise.resolve(typeof r === "function" ? r(data) : r); };
  const msgs = [];
  w.apex.message = { showErrors: (e) => msgs.push(["E", e[0].message]), showPageSuccess: (m) => msgs.push(["S", m]), hidePageSuccess() {} };
  const redirects = [];
  w.apex.navigation = { redirect: (u) => redirects.push(u) };
  w.apex.event = { trigger() {} };
  w.apex.page = { isChanged: () => false };
  w.$v = (n) => items[n];
  w.document.body.insertAdjacentHTML("beforeend",
    "<input id='P50_EMPNO'><button id='loadBtn'></button><button id='saveBtn'></button><button id='openBtn'></button>");

  w.eval(src("vbcs/vbUtils.js"));
  w.eval(src("../demo-app/pages/page50_vbcs_chains.js"));
  const settle = () => new Promise((r) => setTimeout(r, 20));

  await settle();                                   // onPageEnter -> loadEmployee
  assert.equal(items.P50_ENAME, "KING");
  assert.equal(calls[0].data.x01, "demo/getEmployee");
  assert.equal(calls[0].data.x02, "{\"empno\":7839}");

  items.P50_SAL = "5500";
  w.jQuery("#saveBtn").trigger("click");
  await settle();
  const put = calls.find((c) => c.data.x01 === "demo/updateEmployee");
  assert.equal(JSON.parse(put.data.x03).sal, 5500);
  assert.equal(refreshed, 1);                       // employeeSaved -> refreshEmployees -> empCards
  assert.deepEqual(msgs.at(-1), ["S", "Saved: Employee 7839"]);

  w.jQuery("#openBtn").trigger("click");
  await settle();
  assert.equal(calls.at(-1).name, "VB_GET_URL");
  assert.deepEqual(redirects, ["/ords/r/usx/showcase/detail?p51_empno=7839&cs=abc"]);
});
