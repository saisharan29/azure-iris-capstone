# Dashboard design

Mode: operate. The journal presents actual results and pipeline status; it is not a marketing page.

Visual direction: a botanical field journal translated into a restrained data table. Warm paper, dark green ink and a three-species chart. Avoid decorative metrics, fake activity and illustrations that suggest the system is live when it is local.

Tokens: paper #f5f4ed, ink #172e29, secondary #4e625c, line #c9d0c3, accent #22634b, soft #e5e9dd, error #a22828. Georgia headings, system sans for task text and tabular data. Responsive breakpoint 650px, maximum content width 1280px. Visible focus ring, >=44px controls, live status text, semantic table, chart text alternative. The mobile table scrolls within its container.

States: loading, empty, live results, connection error with stale-data notice, local demonstration. Refresh button and automatic 30-second polling use the same guarded request function.
