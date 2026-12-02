// Page 60 — JET chart helpers (Part 8)
// Chart region "Revenue by region", Static ID salesChart, type Line,
// one series per region from:
//   select region, month_dt, revenue from usx_sales order by month_dt
//   (Series: Dynamic, Series Name Column REGION, Label MONTH_DT, Value REVENUE)
// Needs jet/apexJetUtils.js on the page. Item P60_BUDGET (Number, default 1000000).
//
// Paste the function below into:
// Chart region > Attributes > Advanced > Initialization JavaScript Function

function (options) {
  const c = apex.custom.jet.chart;
  return c.init(
    c.valueFormat({ style: "currency", currency: "USD", notation: "compact" }),
    c.dateAxisFormat({ month: "short", year: "2-digit" }),
    c.colors(["#2a6ebb", "#e07a10", "#5c9e31"]),
    c.referenceLine({ value: Number($v("P60_BUDGET")) || 1000000, text: "Budget" }),
    c.legend("bottom"),
    c.zoomAndScroll(),
    c.animation(),
    c.tooltip((ctx) => `${ctx.series}: ${ctx.value}`),
    c.merge({ styleDefaults: { lineWidth: 3 } })
  )(options);
}

// Page 60 also has a Dynamic Action on P60_BUDGET Change -> Refresh region salesChart,
// because the Initialization function runs again on each render.
