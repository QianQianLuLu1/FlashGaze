# 规则、搜索与复选

下文沿用入口的 `fg` 命令缩写。`-r` 指名单 ID，`-v` 指最新版本。示例按同一个相册说明，各步据实读取版本。`--input -` 读取 UTF-8 JSON，也可传入文件路径。返回列表用 `--offset 0 --limit 50` 分页，最多 1000 条。

## 组合选择

例如“选 50 张，每天至少两张，至少 5 张合照，风景不少于 30%，偏爱暖色调”。先用 `prepare` 的目标张数和最低分生成候选，按需看图。然后执行 `fg select "D:/照片" -r trip -v 3 --input -`。

```json
{
  "top": 50, "threshold": 60, "mode": "balanced",
  "per_day": 2,
  "quotas": [{"tag":"合照","min":5},{"tag":"风景","ratio":0.3}],
  "prefer": ["暖色调"], "avoid": ["黑白"]
}
```

- `mode` 默认 `balanced`，综合排序使用技术分 55% 和审美分 45%。未评价的图以中性值占位，显示为未知。`aesthetic` 让有审美评价的优先，`technical` 按技术分排序。`prefer` 和 `avoid` 的精确标签分别加减 10 点排序权重，不改原分。只有用户明确要求个性化时传 `"personalize":true`。
- `keep`、`exclude` 是明确要求保留或排除的编号数组，`eligible` 可把自动挑选限制在一组编号内。不可从模糊的搜索意图推断用户决定。人工保留优先于上限、最低分和去重，冲突会提示。不可重复或在两边同时指定。
- 配额按 `tag` 或 `date`（YYYY-MM-DD）统计。`min` 为至少，`max` 为至多，`count` 为精确数量，`ratio` 为最低占比，按目标张数向上取整。精确百分比先换算成张数并说明取整方式。日期来自 EXIF。重叠标签可同时计数，每组连拍自动入选至多一张。无足够合格照片时报告缺额和原因，不自动降低门槛。
- 每次重新 `select` 都传完整规则。它会更新推荐名单并清掉旧的单步撤销，人工保留和排除持续生效。查看 `summary.quotas`、`ordered_ids`、`shortfall` 与 `warnings`。仍有未分析图时可扩大查看范围后重算。

## 搜图

用户说“找我在海边穿白色衣服的照片”，将可见条件提取为“海边”“白色衣服”。没有明确参照时不能断定哪个人是用户。先用 `fg search "D:/照片" -r trip --query "海边 白色"` 过滤。更复杂的查询用 `--input -`。

```json
{"all":["海边"],"any":["白色外套","白衬衫","白衣"],"exclude":["室内"],"date":"2026-07"}
```

`all` 全部命中、`any` 至少一个、`exclude` 排除、`ids` 限定编号。日期支持年、年月或具体日期。工具做子串查询，宿主负责拆句、同义词和否定关系。对照 `summary.analyzed/pending/invalid_ids`。关键词没有命中时，照片仍可能符合描述。

用户要搜完整相册时，按[逐图核实流程](vision.md#按具体问题逐图核实)执行 `preview --scope all --query "海边穿白色衣服"`，分批提交证据，再用 `search --verified --query "海边穿白色衣服"` 汇总。单独检查 `summary.verification.pending`，未核实和不确定项均不能算作不符合。无法看图则仅报告已有描述、日期或文件名的匹配范围。

## 人工决定

```text
fg review "D:/照片" -r trip --scope all
fg review "D:/照片" -r trip --ids 3,7
fg review "D:/照片" -r trip -v 4 --action swap --photo-id 3 --replace-with 7
fg review "D:/照片" -r trip -v 5 --action undo
```

`keep`、`exclude` 使用 `--photo-id`，分别额外保留和排除；排除后不自动补位。`reset` 恢复自动选择。一次操作后读取新的 `summary.review.revision`。复选中的“第三张”按所示列表映射到真实编号。用户明确要求学习时才执行 `review ... -v 6 --action learn`。只保存公开风格、画质和类别统计，满 20 条有效人工选择才参与推荐，调整不超过 ±5。相同名单重复确认替换原统计。`fg preferences show` 查看，用户指定后可用 `pause`、`resume` 或 `clear`。
