window.BENCHMARK_DATA = {
  "lastUpdate": 1798851278346,
  "repoUrl": "https://github.com/QianQianLuLu1/FlashGaze",
  "entries": {
    "FlashGaze Extras Coverage": [
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "2d94e0889331cf1715919ad89287094276e9f175",
          "message": "docs(ci): 用第三轮实测把单点值改成区间，并记下「拿单样本当结论」这笔账\n\n第三个终验 run 40189037679 也是 success（21 个 job、0 失败，两个 macos extras 产物照样生成）。\n但它把上一版文档里的两处说法打破了：\n\n1. macOS 测试步不是 380/375s 两值，第三轮是 505s；job 全程 661 / 681 / 882s。同一轮 install\n   也从 252s 跳到 349s——同一条腿跨运行波动约 ±35%。上一版据此写的「变成 ~377s 完成」是拿单\n   样本当结论，现改为只报**完成性与区间**：三轮全部跑完、最差 882s = 14.7 分钟。\n2. 由此 headroom 也从「~3.6 倍」下调为「最差一轮仍 ≥2.7 倍」；「真实需求 ~11 分钟」改为「≤15 分钟」。\n   结论方向不变：40 仍是余量天花板，不是实测需求，也不下调。\n\n顺带把倍率按三轮逐一对齐后写成 0.98~1.31 倍（380/302、375/382、505/384），与默认矩阵 1.46 倍\n同带；ubuntu 三轮 302/382/384s 与修复前 306/404s 同区间，无可测变化——ProcessPoolExecutor 未\n指定 mp_context，Linux 默认 fork、worker 不重新导入本模块，所以「ubuntu 不变」本身就是根因\n成立的旁证，而不是遗漏。\n\n教训写进 pitfalls §3.13 与 fixes §4.11：凡按单轮 step 时序下结论，先问「这是几轮采样」。本轮\n我在同一个数字上栽了两次（先是照 58% 停点线性外推 31 分钟，再是拿一轮 380s 当点值），两笔都\n如实记账，不删不改前次表述。\n\n纯文案与注释，无行为改动：ruff / format / mypy 两面 / check_agents_md 全绿，\n契约 18 + 预算 4 + extras-health 规则 7 = 29 条通过。",
          "timestamp": "2026-10-25T11:59:05Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/2d94e0889331cf1715919ad89287094276e9f175"
        },
        "date": 1792965382973,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-25T21:56:11.127343+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-25T21:56:11.127343+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-25T21:56:11.127343+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-25T21:56:11.127343+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-25T21:56:11.127343+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "2d94e0889331cf1715919ad89287094276e9f175",
          "message": "docs(ci): 用第三轮实测把单点值改成区间，并记下「拿单样本当结论」这笔账\n\n第三个终验 run 40189037679 也是 success（21 个 job、0 失败，两个 macos extras 产物照样生成）。\n但它把上一版文档里的两处说法打破了：\n\n1. macOS 测试步不是 380/375s 两值，第三轮是 505s；job 全程 661 / 681 / 882s。同一轮 install\n   也从 252s 跳到 349s——同一条腿跨运行波动约 ±35%。上一版据此写的「变成 ~377s 完成」是拿单\n   样本当结论，现改为只报**完成性与区间**：三轮全部跑完、最差 882s = 14.7 分钟。\n2. 由此 headroom 也从「~3.6 倍」下调为「最差一轮仍 ≥2.7 倍」；「真实需求 ~11 分钟」改为「≤15 分钟」。\n   结论方向不变：40 仍是余量天花板，不是实测需求，也不下调。\n\n顺带把倍率按三轮逐一对齐后写成 0.98~1.31 倍（380/302、375/382、505/384），与默认矩阵 1.46 倍\n同带；ubuntu 三轮 302/382/384s 与修复前 306/404s 同区间，无可测变化——ProcessPoolExecutor 未\n指定 mp_context，Linux 默认 fork、worker 不重新导入本模块，所以「ubuntu 不变」本身就是根因\n成立的旁证，而不是遗漏。\n\n教训写进 pitfalls §3.13 与 fixes §4.11：凡按单轮 step 时序下结论，先问「这是几轮采样」。本轮\n我在同一个数字上栽了两次（先是照 58% 停点线性外推 31 分钟，再是拿一轮 380s 当点值），两笔都\n如实记账，不删不改前次表述。\n\n纯文案与注释，无行为改动：ruff / format / mypy 两面 / check_agents_md 全绿，\n契约 18 + 预算 4 + extras-health 规则 7 = 29 条通过。",
          "timestamp": "2026-10-25T11:59:05Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/2d94e0889331cf1715919ad89287094276e9f175"
        },
        "date": 1793031435441,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T16:17:04.218904+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T16:17:04.218904+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T16:17:04.218904+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T16:17:04.218904+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T16:17:04.218904+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "2d94e0889331cf1715919ad89287094276e9f175",
          "message": "docs(ci): 用第三轮实测把单点值改成区间，并记下「拿单样本当结论」这笔账\n\n第三个终验 run 40189037679 也是 success（21 个 job、0 失败，两个 macos extras 产物照样生成）。\n但它把上一版文档里的两处说法打破了：\n\n1. macOS 测试步不是 380/375s 两值，第三轮是 505s；job 全程 661 / 681 / 882s。同一轮 install\n   也从 252s 跳到 349s——同一条腿跨运行波动约 ±35%。上一版据此写的「变成 ~377s 完成」是拿单\n   样本当结论，现改为只报**完成性与区间**：三轮全部跑完、最差 882s = 14.7 分钟。\n2. 由此 headroom 也从「~3.6 倍」下调为「最差一轮仍 ≥2.7 倍」；「真实需求 ~11 分钟」改为「≤15 分钟」。\n   结论方向不变：40 仍是余量天花板，不是实测需求，也不下调。\n\n顺带把倍率按三轮逐一对齐后写成 0.98~1.31 倍（380/302、375/382、505/384），与默认矩阵 1.46 倍\n同带；ubuntu 三轮 302/382/384s 与修复前 306/404s 同区间，无可测变化——ProcessPoolExecutor 未\n指定 mp_context，Linux 默认 fork、worker 不重新导入本模块，所以「ubuntu 不变」本身就是根因\n成立的旁证，而不是遗漏。\n\n教训写进 pitfalls §3.13 与 fixes §4.11：凡按单轮 step 时序下结论，先问「这是几轮采样」。本轮\n我在同一个数字上栽了两次（先是照 58% 停点线性外推 31 分钟，再是拿一轮 380s 当点值），两笔都\n如实记账，不删不改前次表述。\n\n纯文案与注释，无行为改动：ruff / format / mypy 两面 / check_agents_md 全绿，\n契约 18 + 预算 4 + extras-health 规则 7 = 29 条通过。",
          "timestamp": "2026-10-25T11:59:05Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/2d94e0889331cf1715919ad89287094276e9f175"
        },
        "date": 1793056600664,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T23:16:30.660324+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T23:16:30.660324+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T23:16:30.660324+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T23:16:30.660324+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-26T23:16:30.660324+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "2d94e0889331cf1715919ad89287094276e9f175",
          "message": "docs(ci): 用第三轮实测把单点值改成区间，并记下「拿单样本当结论」这笔账\n\n第三个终验 run 40189037679 也是 success（21 个 job、0 失败，两个 macos extras 产物照样生成）。\n但它把上一版文档里的两处说法打破了：\n\n1. macOS 测试步不是 380/375s 两值，第三轮是 505s；job 全程 661 / 681 / 882s。同一轮 install\n   也从 252s 跳到 349s——同一条腿跨运行波动约 ±35%。上一版据此写的「变成 ~377s 完成」是拿单\n   样本当结论，现改为只报**完成性与区间**：三轮全部跑完、最差 882s = 14.7 分钟。\n2. 由此 headroom 也从「~3.6 倍」下调为「最差一轮仍 ≥2.7 倍」；「真实需求 ~11 分钟」改为「≤15 分钟」。\n   结论方向不变：40 仍是余量天花板，不是实测需求，也不下调。\n\n顺带把倍率按三轮逐一对齐后写成 0.98~1.31 倍（380/302、375/382、505/384），与默认矩阵 1.46 倍\n同带；ubuntu 三轮 302/382/384s 与修复前 306/404s 同区间，无可测变化——ProcessPoolExecutor 未\n指定 mp_context，Linux 默认 fork、worker 不重新导入本模块，所以「ubuntu 不变」本身就是根因\n成立的旁证，而不是遗漏。\n\n教训写进 pitfalls §3.13 与 fixes §4.11：凡按单轮 step 时序下结论，先问「这是几轮采样」。本轮\n我在同一个数字上栽了两次（先是照 58% 停点线性外推 31 分钟，再是拿一轮 380s 当点值），两笔都\n如实记账，不删不改前次表述。\n\n纯文案与注释，无行为改动：ruff / format / mypy 两面 / check_agents_md 全绿，\n契约 18 + 预算 4 + extras-health 规则 7 = 29 条通过。",
          "timestamp": "2026-10-25T11:59:05Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/2d94e0889331cf1715919ad89287094276e9f175"
        },
        "date": 1793142599473,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-27T23:09:42.584331+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-27T23:09:42.584331+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-27T23:09:42.584331+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-27T23:09:42.584331+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-27T23:09:42.584331+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793230046315,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-28T23:27:16.452913+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-28T23:27:16.452913+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-28T23:27:16.452913+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-28T23:27:16.452913+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-28T23:27:16.452913+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793316609378,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-29T23:29:58.397846+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-29T23:29:58.397846+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-29T23:29:58.397846+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-29T23:29:58.397846+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-29T23:29:58.397846+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793401633531,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-30T23:07:04.493803+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-30T23:07:04.493803+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-30T23:07:04.493803+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-30T23:07:04.493803+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-30T23:07:04.493803+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793486418298,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-31T22:40:05.864978+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-31T22:40:05.864978+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-31T22:40:05.864978+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-31T22:40:05.864978+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-10-31T22:40:05.864978+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793573915376,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-01T22:58:25.468997+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-01T22:58:25.468997+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-01T22:58:25.468997+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-01T22:58:25.468997+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-01T22:58:25.468997+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793648351078,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-02T19:38:56.572982+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-02T19:38:56.572982+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-02T19:38:56.572982+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-02T19:38:56.572982+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-02T19:38:56.572982+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793670500421,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-03T01:48:09.450051+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-03T01:48:09.450051+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-03T01:48:09.450051+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-03T01:48:09.450051+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-03T01:48:09.450051+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793751089747,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-04T00:11:17.669263+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-04T00:11:17.669263+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-04T00:11:17.669263+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-04T00:11:17.669263+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-04T00:11:17.669263+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793838810953,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-05T00:33:10.426250+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-05T00:33:10.426250+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-05T00:33:10.426250+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-05T00:33:10.426250+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-05T00:33:10.426250+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "68c086b37dd5208f06bca1959a2e1d3ae81fa658",
          "message": "docs(ci): 把 step 8 的判据按触发事件拆开，改掉我自己混用的 20s\n\npush f3b8187 后 run 40706255565 的 step 8 是 6s 而非我写的「20s 量级」。查下来是我把两个\n分支的口径混了：20s 属于含 bench_full 的 nightly，push 走 quick 集（8 通过 + 1 去选）。\n正确的同触发对照是同为 push 的修复前绿 run 40191369021，step 8 也是 6s——逐字相同才算\n基准真在跑。判据按触发事件分别取（push ≈6s / schedule ≈20s），否则下一轮会把一条绿 run\n读成可疑。\n\n同时记录 push 分支已终验通过（steps 10~13 由整批 skipped 变回 success，即\nbenchmark-head.json 真实产出），并如实标注 schedule 分支仍无第二样本：本机既无 gh 也无\nGITHUB_TOKEN，workflow_dispatch full=true 无法从这里触发，只能等下一轮 18:00 UTC 定时。",
          "timestamp": "2026-10-28T14:28:44Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/68c086b37dd5208f06bca1959a2e1d3ae81fa658"
        },
        "date": 1793924894583,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T00:28:03.123850+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T00:28:03.123850+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T00:28:03.123850+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T00:28:03.123850+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T00:28:03.123850+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794009390078,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T23:56:17.417140+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T23:56:17.417140+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T23:56:17.417140+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T23:56:17.417140+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-06T23:56:17.417140+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794092274849,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-07T22:57:43.623627+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-07T22:57:43.623627+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-07T22:57:43.623627+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-07T22:57:43.623627+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-07T22:57:43.623627+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794179101952,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-08T23:04:48.122900+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-08T23:04:48.122900+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-08T23:04:48.122900+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-08T23:04:48.122900+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-08T23:04:48.122900+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794254263375,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-09T19:57:32.462306+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-09T19:57:32.462306+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-09T19:57:32.462306+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-09T19:57:32.462306+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-09T19:57:32.462306+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794277227800,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-10T02:20:16.916989+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-10T02:20:16.916989+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-10T02:20:16.916989+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-10T02:20:16.916989+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-10T02:20:16.916989+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794355921211,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-11T00:11:50.467647+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-11T00:11:50.467647+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-11T00:11:50.467647+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-11T00:11:50.467647+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-11T00:11:50.467647+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794447905796,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-12T01:44:55.026691+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-12T01:44:55.026691+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-12T01:44:55.026691+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-12T01:44:55.026691+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-12T01:44:55.026691+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794530056409,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-13T00:34:05.734397+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-13T00:34:05.734397+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-13T00:34:05.734397+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-13T00:34:05.734397+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-13T00:34:05.734397+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794616184843,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T00:29:33.969706+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T00:29:33.969706+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T00:29:33.969706+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T00:29:33.969706+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T00:29:33.969706+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794697706721,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T23:08:11.710507+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T23:08:11.710507+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T23:08:11.710507+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T23:08:11.710507+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-14T23:08:11.710507+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794785631439,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-15T23:33:40.865485+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-15T23:33:40.865485+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-15T23:33:40.865485+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-15T23:33:40.865485+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-15T23:33:40.865485+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794858129646,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-16T19:41:57.156608+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-16T19:41:57.156608+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-16T19:41:57.156608+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-16T19:41:57.156608+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-16T19:41:57.156608+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794883172611,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-17T02:39:20.901871+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-17T02:39:20.901871+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-17T02:39:20.901871+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-17T02:39:20.901871+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-17T02:39:20.901871+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1794966445376,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-18T01:47:07.456503+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-18T01:47:07.456503+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-18T01:47:07.456503+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-18T01:47:07.456503+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-18T01:47:07.456503+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795051567933,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-19T01:25:56.904275+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-19T01:25:56.904275+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-19T01:25:56.904275+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-19T01:25:56.904275+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-19T01:25:56.904275+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795138137359,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-20T01:28:41.964380+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-20T01:28:41.964380+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-20T01:28:41.964380+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-20T01:28:41.964380+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-20T01:28:41.964380+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795222861552,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T01:00:51.929361+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T01:00:51.929361+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T01:00:51.929361+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T01:00:51.929361+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T01:00:51.929361+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795305551175,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T23:59:01.596970+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T23:59:01.596970+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T23:59:01.596970+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T23:59:01.596970+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-21T23:59:01.596970+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795393680772,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T00:27:49.581030+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T00:27:49.581030+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T00:27:49.581030+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T00:27:49.581030+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T00:27:49.581030+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795469287206,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T21:27:49.106619+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T21:27:49.106619+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T21:27:49.106619+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T21:27:49.106619+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-23T21:27:49.106619+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795494685253,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-24T04:31:12.521811+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-24T04:31:12.521811+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-24T04:31:12.521811+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-24T04:31:12.521811+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-24T04:31:12.521811+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795576354815,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-25T03:12:22.867541+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-25T03:12:22.867541+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-25T03:12:22.867541+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-25T03:12:22.867541+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-25T03:12:22.867541+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795659768811,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-26T02:22:39.794954+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-26T02:22:39.794954+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-26T02:22:39.794954+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-26T02:22:39.794954+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-26T02:22:39.794954+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795746215873,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-27T02:23:23.309289+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-27T02:23:23.309289+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-27T02:23:23.309289+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-27T02:23:23.309289+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-27T02:23:23.309289+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795831826172,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-28T02:10:10.464511+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-28T02:10:10.464511+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-28T02:10:10.464511+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-28T02:10:10.464511+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-28T02:10:10.464511+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1795913186335,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-29T00:46:17.045595+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-29T00:46:17.045595+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-29T00:46:17.045595+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-29T00:46:17.045595+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-29T00:46:17.045595+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796002231126,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T01:30:15.142832+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T01:30:15.142832+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T01:30:15.142832+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T01:30:15.142832+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T01:30:15.142832+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796078153451,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T22:35:39.000737+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T22:35:39.000737+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T22:35:39.000737+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T22:35:39.000737+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-11-30T22:35:39.000737+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796116123628,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-01T09:08:31.309610+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-01T09:08:31.309610+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-01T09:08:31.309610+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-01T09:08:31.309610+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-01T09:08:31.309610+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796226454513,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-02T15:47:24.166422+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-02T15:47:24.166422+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-02T15:47:24.166422+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-02T15:47:24.166422+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-02T15:47:24.166422+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796329431821,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-03T20:23:42.705011+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-03T20:23:42.705011+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-03T20:23:42.705011+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-03T20:23:42.705011+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-03T20:23:42.705011+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796435813796,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-05T01:56:41.887125+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-05T01:56:41.887125+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-05T01:56:41.887125+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-05T01:56:41.887125+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-05T01:56:41.887125+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796519398648,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-06T01:09:49.020817+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-06T01:09:49.020817+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-06T01:09:49.020817+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-06T01:09:49.020817+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-06T01:09:49.020817+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796606667873,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T01:24:19.443325+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T01:24:19.443325+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T01:24:19.443325+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T01:24:19.443325+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T01:24:19.443325+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796684279097,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T22:57:46.244273+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T22:57:46.244273+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T22:57:46.244273+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T22:57:46.244273+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-07T22:57:46.244273+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796711889208,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-08T06:37:57.031999+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-08T06:37:57.031999+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-08T06:37:57.031999+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-08T06:37:57.031999+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-08T06:37:57.031999+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796789851419,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-09T04:17:20.161349+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-09T04:17:20.161349+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-09T04:17:20.161349+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-09T04:17:20.161349+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-09T04:17:20.161349+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796891239219,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-10T08:27:09.502845+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-10T08:27:09.502845+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-10T08:27:09.502845+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-10T08:27:09.502845+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-10T08:27:09.502845+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "committer": {
            "name": "FlashGaze Init",
            "email": "init@flashgaze.local"
          },
          "id": "8d35cee54aa340a9a5abdb85f86b9ffbc058208f",
          "message": "docs(ci): §11 补本轮的五项口径与 tip 运行结论，并说明那几条 cancelled 不是失败\n\n§1–§5 五项口径是为 gh-pages 那轮写的，第四轮（§11）此前只给了根因/修法/红绿表，读者要自己\n推断五项是否沿用。补 §11.0 逐条写死：依赖 0 新增（git diff 只有 tests/ 与 docs/）、启动与验证\n命令、错误处理（不动生产分支，被测工具的 rc=2 与四类分类语义保持；新增的是测试侧「解码失败在\nPOSIX 抛异常、在 Windows 返回 None」这一口径）、参数校验（复用 _run 的 encoding 入参，守卫无\n入参、不设白名单）、基础测试用例（指向 11.4 的正常/异常/边界三类红绿表）。\n\n另记录文档跟进提交的远端结果：8b1345d / 5232bbe / 50c4713 的 CI 因 concurrency.cancel-in-progress\n被后续推送取消 —— cancelled 不是 failure，是我连推文档的副作用；tip 475633d 的 CI run\n42206547889 = success（21 job，0 非绿）、Benchmark 42206548111 = success，gh-pages 推进到\nf8bef9a8。纯文档，无代码改动。",
          "timestamp": "2026-11-06T11:30:30Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8d35cee54aa340a9a5abdb85f86b9ffbc058208f"
        },
        "date": 1796982929127,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.71,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-11T09:55:19.353941+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-11T09:55:19.353941+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-11T09:55:19.353941+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-11T09:55:19.353941+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-11T09:55:19.353941+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "081f27c0b2afe617397bc97e04426b9af76ad336",
          "message": "docs(p4): 复用纪律固化与架构文档更新（C3 收尾）\\n\\n- AGENTS.md 新增 §6a 复用纪律十条（五步法/错误语义留调用方/冻结契约/\\n  分层序/别名 shim/spawn 红线/旋钮真源/编排真源/报告形态冻结/测试工厂）\\n- §6 关键文件路径补 6 个新模块与治理测试资产（golden/factories/\\n  selection/pipeline/dup_report/setup-flashgaze action）\\n- architecture.md 新增 §2.5：治理后公共底座模块表 + 依赖分层序 +\\n  别名 shim 清单（按其自身维护约定同步）\\n- check_agents_md 守卫 PASS（1-9 节结构未被 §6a 破坏）",
          "timestamp": "2026-12-12T09:18:37Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/081f27c0b2afe617397bc97e04426b9af76ad336"
        },
        "date": 1797070764010,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.39,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-12T10:19:13.327184+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-12T10:19:13.327184+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-12T10:19:13.327184+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-12T10:19:13.327184+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-12T10:19:13.327184+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "6992e69b8982177da084b89135861612d51608b2",
          "message": "docs(p4): 记录 CI #43 三红根因（§4.15）与「平台可变字节」新坑（§3.16）\n\n- fixes.md §4.15：run 48959328497 的 11 红逐条归因（golden 分隔符 / ruff format /\n  mypy 10–11 条），含「windows py3.12 未复现、不声称已修」的边界声明；\n  CI 终验写入 run 49001145267（= #44，21 job = 20 success + 1 skipped，0 失败）。\n- pitfalls.md §3.16：快照由单一平台生成时，比对入口必须对**两侧**归一\n  「平台可变字节」（临时目录前缀 + 路径分隔符），且归一必须带反向对照，\n  否则退化为吞差异；顺带记「新增测试也要过 ruff/mypy」与 os.name vs sys.platform。\n\n仅文档，代码零改动。",
          "timestamp": "2026-12-12T17:30:32Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/6992e69b8982177da084b89135861612d51608b2"
        },
        "date": 1797149531136,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 87.39,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-13T08:11:55.466385+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-13T08:11:55.466385+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-13T08:11:55.466385+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 83.72,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-13T08:11:55.466385+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-13T08:11:55.466385+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "c5b90fb1ed58bc4ddb7f4581e396d3db023d913c",
          "message": "test(mcp): 为真实 stdio 会话设置失败时限并记录服务端阻塞堆栈",
          "timestamp": "2026-12-13T13:05:59Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/c5b90fb1ed58bc4ddb7f4581e396d3db023d913c"
        },
        "date": 1797238001343,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-14T08:46:24.637301+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-14T08:46:24.637301+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-14T08:46:24.637301+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-14T08:46:24.637301+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 51.11,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-14T08:46:24.637301+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797316869398,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T06:40:57.692375+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T06:40:57.692375+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T06:40:57.692375+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T06:40:57.692375+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T06:40:57.692375+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797346196947,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T14:49:44.486055+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T14:49:44.486055+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T14:49:44.486055+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T14:49:44.486055+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-15T14:49:44.486055+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797412068718,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-16T09:07:36.126332+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-16T09:07:36.126332+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-16T09:07:36.126332+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-16T09:07:36.126332+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-16T09:07:36.126332+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797469692569,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T01:08:03.695105+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T01:08:03.695105+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T01:08:03.695105+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T01:08:03.695105+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T01:08:03.695105+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797548404494,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T22:59:55.219628+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T22:59:55.219628+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T22:59:55.219628+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T22:59:55.219628+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-17T22:59:55.219628+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797634584309,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-18T22:55:57.017072+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-18T22:55:57.017072+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-18T22:55:57.017072+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-18T22:55:57.017072+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-18T22:55:57.017072+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "fc444f9b9e147241580c2599f2ae2b33cd0a8db0",
          "message": "test(image-io): 分开验证像素预算与截断图解码，隔离人像库全局设置",
          "timestamp": "2026-12-14T13:04:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/fc444f9b9e147241580c2599f2ae2b33cd0a8db0"
        },
        "date": 1797718735159,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 89.44,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-19T22:18:43.792064+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-19T22:18:43.792064+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-19T22:18:43.792064+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-19T22:18:43.792064+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-19T22:18:43.792064+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "d2d74a68266e81d1857007c470e9dc61a94a0723",
          "message": "fix: 校验 MCP 目录边界、持久化夜间健康历史并修复排队图片误超时\n\n统一预检、评分和导出的允许根校验。夜间任务回读确认历史后更新锁和专用告警。阶段一按子进程实际开工时间计算单图时限，限量派发并回收挂起进程。",
          "timestamp": "2026-12-20T12:30:45Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/d2d74a68266e81d1857007c470e9dc61a94a0723"
        },
        "date": 1797806079001,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.29,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-20T22:34:24.569491+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 85.77,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-20T22:34:24.569491+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-20T22:34:24.569491+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-20T22:34:24.569491+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-20T22:34:24.569491+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "b96d502d6a7bde7eedb7591c00c2ca97a8d10001",
          "message": "fix: 保留 WebUI 零权重并让 MCP 省略降采样参数时继承配置\n\n仅提交已启用维度的权重，有效滑块全零时沿用配置。MCP 预检和执行区分省略与显式 false，保持工具签名及入参类型兼容。\n\n增加表单、浏览器和五工具配置回归，使用 4K 与 2048 像素图片验证 stdio 评分、导出与清理预览。",
          "timestamp": "2026-12-21T13:07:58Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/b96d502d6a7bde7eedb7591c00c2ca97a8d10001"
        },
        "date": 1797903392603,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.82,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-22T01:36:04.987393+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 86,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-22T01:36:04.987393+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-22T01:36:04.987393+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 86.05,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-22T01:36:04.987393+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 62.22,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-22T01:36:04.987393+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "8ecf2d031077198f87e05b7719940a696d507b09",
          "message": "fix(ci): 修复审计摘要的 UTF-8 解码问题并更新项目文档\n\n为 Bash 变量补齐边界，增加不同区域设置下的审计输出回归测试。同步 CLI、MCP 帮助和使用指南，整理维护文档与后续开发规划。",
          "timestamp": "2026-12-22T14:34:43Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8ecf2d031077198f87e05b7719940a696d507b09"
        },
        "date": 1797984096944,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 91,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T00:01:18.871765+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 87.88,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T00:01:18.871765+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T00:01:18.871765+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T00:01:18.871765+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 64.1,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T00:01:18.871765+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "8ecf2d031077198f87e05b7719940a696d507b09",
          "message": "fix(ci): 修复审计摘要的 UTF-8 解码问题并更新项目文档\n\n为 Bash 变量补齐边界，增加不同区域设置下的审计输出回归测试。同步 CLI、MCP 帮助和使用指南，整理维护文档与后续开发规划。",
          "timestamp": "2026-12-22T14:34:43Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8ecf2d031077198f87e05b7719940a696d507b09"
        },
        "date": 1798070083225,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 91,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T23:54:26.960686+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 87.88,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T23:54:26.960686+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T23:54:26.960686+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T23:54:26.960686+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 64.1,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-23T23:54:26.960686+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "8ecf2d031077198f87e05b7719940a696d507b09",
          "message": "fix(ci): 修复审计摘要的 UTF-8 解码问题并更新项目文档\n\n为 Bash 变量补齐边界，增加不同区域设置下的审计输出回归测试。同步 CLI、MCP 帮助和使用指南，整理维护文档与后续开发规划。",
          "timestamp": "2026-12-22T14:34:43Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/8ecf2d031077198f87e05b7719940a696d507b09"
        },
        "date": 1798155518649,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 91,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-24T23:38:22.155566+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 87.88,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-24T23:38:22.155566+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-24T23:38:22.155566+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-24T23:38:22.155566+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 64.1,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-24T23:38:22.155566+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "403fa158af3ec46dc0080e5b03a91b2483837bbf",
          "message": "docs(skill): 补充中英文展示元数据并移除后续开发规划文档",
          "timestamp": "2026-12-25T08:19:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/403fa158af3ec46dc0080e5b03a91b2483837bbf"
        },
        "date": 1798241836831,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 91,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-25T23:36:53.763453+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 87.88,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-25T23:36:53.763453+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-25T23:36:53.763453+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-25T23:36:53.763453+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 64.1,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-25T23:36:53.763453+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "403fa158af3ec46dc0080e5b03a91b2483837bbf",
          "message": "docs(skill): 补充中英文展示元数据并移除后续开发规划文档",
          "timestamp": "2026-12-25T08:19:36Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/403fa158af3ec46dc0080e5b03a91b2483837bbf"
        },
        "date": 1798325886093,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 91,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-26T22:57:48.325488+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 87.88,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-26T22:57:48.325488+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-26T22:57:48.325488+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-26T22:57:48.325488+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 64.1,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-26T22:57:48.325488+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1c50eab4b37433642dffc945c7e39f592380b092",
          "message": "feat(selection): 增强智能选片、跨端复选和原图保护\n\n支持连拍择优、日期场景人物均衡、内容分类、瑕疵提示、用途预览和可选的本机偏好学习。\n\n在 CLI、MCP 和网页共享复选名单和单步撤销。清理时保护各份名单中手动保留和换入的原图，并覆盖旧任务续跑和跨入口回归测试。",
          "timestamp": "2026-12-27T12:58:09Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1c50eab4b37433642dffc945c7e39f592380b092"
        },
        "date": 1798412656628,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.41,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-27T23:03:57.707245+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 89.69,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-27T23:03:57.707245+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-27T23:03:57.707245+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-27T23:03:57.707245+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 90.78,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-27T23:03:57.707245+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "24bccfbadf427790bf8ae09fbddc0e16e8259ddb",
          "message": "feat(skill): 升级至 0.3.0，复用宿主模型选片、搜图和制作分享图\n\n分离通用 Skill 与独立程序，支持本地断点初筛、分批看图、按问题核实和配额选片。\n\n加入八种成品预设、分类复制、原图保护与回收恢复，并补充打包工具、使用文档和回归测试。",
          "timestamp": "2026-12-27T23:39:40Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/24bccfbadf427790bf8ae09fbddc0e16e8259ddb"
        },
        "date": 1798511800790,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.41,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-29T02:36:22.839294+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 89.69,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-29T02:36:22.839294+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-29T02:36:22.839294+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-29T02:36:22.839294+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 90.78,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-29T02:36:22.839294+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "24bccfbadf427790bf8ae09fbddc0e16e8259ddb",
          "message": "feat(skill): 升级至 0.3.0，复用宿主模型选片、搜图和制作分享图\n\n分离通用 Skill 与独立程序，支持本地断点初筛、分批看图、按问题核实和配额选片。\n\n加入八种成品预设、分类复制、原图保护与回收恢复，并补充打包工具、使用文档和回归测试。",
          "timestamp": "2026-12-27T23:39:40Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/24bccfbadf427790bf8ae09fbddc0e16e8259ddb"
        },
        "date": 1798591749772,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.41,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-30T00:48:43.977542+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 89.69,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-30T00:48:43.977542+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-30T00:48:43.977542+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-30T00:48:43.977542+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 90.78,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-30T00:48:43.977542+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1e64549bc4b26b6fb690734c076fbb3f6556e9df",
          "message": "docs: 修订选片与发布指南，限制日常验收累计用时为 120 秒\n\n同步中英文命令参考和 Skill 操作说明，明确复选、清理及恢复条件。日常开发仅验证相关改动，修复后只复跑失败项一次，完整验收按需执行。",
          "timestamp": "2026-12-30T07:36:55Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1e64549bc4b26b6fb690734c076fbb3f6556e9df"
        },
        "date": 1798677546500,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.41,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-31T00:38:49.923419+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 89.69,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-31T00:38:49.923419+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-31T00:38:49.923419+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-31T00:38:49.923419+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 90.78,
            "range": "RANGE",
            "unit": "%",
            "extra": "2026-12-31T00:38:49.923419+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1e64549bc4b26b6fb690734c076fbb3f6556e9df",
          "message": "docs: 修订选片与发布指南，限制日常验收累计用时为 120 秒\n\n同步中英文命令参考和 Skill 操作说明，明确复选、清理及恢复条件。日常开发仅验证相关改动，修复后只复跑失败项一次，完整验收按需执行。",
          "timestamp": "2026-12-30T07:36:55Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1e64549bc4b26b6fb690734c076fbb3f6556e9df"
        },
        "date": 1798764365204,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.41,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-01T00:45:50.125167+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 89.69,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-01T00:45:50.125167+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-01T00:45:50.125167+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-01T00:45:50.125167+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 90.78,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-01T00:45:50.125167+00:00"
          }
        ]
      },
      {
        "commit": {
          "author": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "committer": {
            "name": "QianQianLuLu1",
            "username": "QianQianLuLu1",
            "email": "283140742+QianQianLuLu1@users.noreply.github.com"
          },
          "id": "1e64549bc4b26b6fb690734c076fbb3f6556e9df",
          "message": "docs: 修订选片与发布指南，限制日常验收累计用时为 120 秒\n\n同步中英文命令参考和 Skill 操作说明，明确复选、清理及恢复条件。日常开发仅验证相关改动，修复后只复跑失败项一次，完整验收按需执行。",
          "timestamp": "2026-12-30T07:36:55Z",
          "url": "https://github.com/QianQianLuLu1/FlashGaze/commit/1e64549bc4b26b6fb690734c076fbb3f6556e9df"
        },
        "date": 1798851277524,
        "tool": "customSmallerIsBetter",
        "benches": [
          {
            "name": "flashgaze.mcp_server",
            "value": 90.41,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-02T00:54:20.784273+00:00"
          },
          {
            "name": "flashgaze.webui.app",
            "value": 89.69,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-02T00:54:20.784273+00:00"
          },
          {
            "name": "flashgaze.core.xlsx_exporter",
            "value": 100,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-02T00:54:20.784273+00:00"
          },
          {
            "name": "flashgaze.core.deduplicator",
            "value": 89.02,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-02T00:54:20.784273+00:00"
          },
          {
            "name": "flashgaze.core.portrait_engine",
            "value": 90.78,
            "range": "RANGE",
            "unit": "%",
            "extra": "2027-01-02T00:54:20.784273+00:00"
          }
        ]
      }
    ]
  }
}