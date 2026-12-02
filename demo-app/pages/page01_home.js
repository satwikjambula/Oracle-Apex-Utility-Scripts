// Page 1 — Home (Part 1: setup and version detection)
// Page > JavaScript > Execute when Page Loads
(function () {
  const { utils } = apex.custom.util.publicFunctions;
  const v = utils.apexVersion;

  const lines = [
    `APEX version: ${v.string || "unknown"}`,
    `isAtLeast(26, 1): ${utils.isAtLeast(26, 1)}`,
    `isAtLeast(26, 2): ${utils.isAtLeast(26, 2)}`,
    `apex.region.multipleRefresh available: ${typeof apex.region.multipleRefresh === "function"}`,
    `apex.util.applyNamedTemplate available: ${typeof apex.util.applyNamedTemplate === "function"}`
  ];

  // Static Content region, Static ID "versionInfo". Text only, never HTML.
  const $out = $("<ul>", { class: "t-Report-report" });
  lines.forEach((l) => $("<li>", { text: l }).appendTo($out));
  $("#versionInfo .t-Region-body").empty().append($out);
})();
