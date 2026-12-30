# 规则、搜索与复选

下文沿用入口的 `fg` 命令缩写。`-r` 指名单 ID，`-v` 取当前的 `summary.review.revision`。`--input -` 从标准输入读取 UTF-8 JSON 对象，也可将 `-` 换成文件路径，输入上限为 1 MiB。`select`、`search` 和 `review` 的 `images` 列表用 `--offset 0 --limit 50` 分页，每页最多 1000 条。

## 组合选择

例如“选 50 张，每天至少两张，至少 5 张合照，风景不少于 30%，偏爱暖色调”。用 `prepare` 生成候选，按需看图并记录标签，再执行 `fg select "D:/照片" -r trip -v 3 --input -`。

```json
{
  "top": 50, "mode": "balanced",
  "per_day": 2,
  "quotas": [{"tag":"合照","min":5},{"tag":"风景","ratio":0.3}],
  "prefer": ["暖色调"]
}
```

- `mode` 默认 `balanced`，按技术分 55% 和审美分 45% 排序。缺少审美分时用 50 参与计算，原值仍为未知。`aesthetic` 更看重审美分，`technical` 以技术分为基础。每个精确命中的 `prefer` 或 `avoid` 标签分别为排序加或减 10 分，原分不变。用户明确要求个性化时传 `"personalize":true`。
- `keep`、`exclude` 分别填写用户明确要求保留和排除的编号，数组内不能重复，两组不能重叠。`eligible` 可限定自动选择的编号范围。人工保留优先于上限、最低分和去重。
- 配额按 `tag` 或 `date`（YYYY-MM-DD）统计。`min` 为至少，`max` 为至多，`count` 为精确数量，`ratio` 为最低占比，按目标张数向上取整。精确百分比先换算成张数并说明取整方式。日期来自 EXIF。重叠标签可同时计数，每组连拍自动入选至多一张。无足够合格照片时报告缺额和原因，不自动降低门槛。
- 重新 `select` 时，省略 `top` 和 `threshold` 会沿用名单中的目标张数和最低分。人工保留与排除继续生效，其他筛选条件按次提交。重新选择会清除上一次单步撤销记录。检查 `summary` 中的 `quotas`、`ordered_ids`、`shortfall` 和 `warnings`，仍有未分析图时可扩大查看范围后重算。

## 搜图

用户说“找我在海边穿白色衣服的照片”，可用 `fg search "D:/照片" -r trip --query "海边 白色"` 初筛。没有明确参照时不能断定哪个人是用户。如果还要求限定在 2026 年 7 月、排除室内照片，可用 `fg search "D:/照片" -r trip --input -` 提交以下条件。

```json
{"all":["海边"],"any":["白色外套","白衬衫","白衣"],"exclude":["室内"],"date":"2026-07"}
```

`all` 要求全部命中，`any` 至少命中一项，`ids` 限定编号。非空的 `exclude` 会同时排除命中所列词和没有常规观察记录的照片。日期支持年、年月或具体日期。工具按子串匹配，宿主负责拆句和处理同义词。对照 `summary` 中的 `analyzed`、`pending` 和 `invalid_ids`，关键词未命中时照片仍可能符合描述。

用户要搜完整相册时，按[逐图核实流程](vision.md#按具体问题逐图核实)执行 `preview --scope all --query "海边穿白色衣服"`，分批提交证据，再用 `search --verified --query "海边穿白色衣服"` 汇总。单独检查 `summary.verification.pending`，未核实和不确定项均不能算作不符合。无法看图则仅报告已有描述、日期或文件名的匹配范围。

## 人工决定

```text
fg review "D:/照片" -r trip --scope all
fg review "D:/照片" -r trip --ids 3,7
fg review "D:/照片" -r trip -v 4 --action swap --photo-id 3 --replace-with 7
fg review "D:/照片" -r trip -v 5 --action undo
```

`review` 默认执行 `show`，其余操作均需 `-v`。把“第三张”按展示顺序映射到真实编号。`keep` 和 `exclude` 通过 `--photo-id` 保留或排除指定照片，排除后不自动补位。`swap` 将已选照片换为未入选照片，`undo` 撤销最近一次手动修改，`reset` 恢复自动选择。修改后读取返回的新版本。`export` 和 `learn` 不递增名单版本。

用户明确要求学习时，用当前版本执行 `review` 的 `--action learn`。首次学习需有有效的人工选择。重复学习同一名单会替换其统计，撤销全部人工决定后再次学习会移除该名单的原有贡献。偏好只记录预定义风格、画质和类别的统计信息。启用个性化且学习未暂停时，累计满 20 条有效人工选择才参与推荐，调整不超过 ±5 分。用 `fg preferences show` 查看，按需将 `show` 换成 `pause`、`resume` 或 `clear`。
