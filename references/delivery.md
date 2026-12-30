# 生成成品、分类与恢复

## 分享图或原件

`render` 默认生成预览，可用宿主打开 `summary.preview`。用户只要求预览时停在这里。用户明确要求导出时加 `--apply`，工具在 `精选/成品` 下新建文件夹。要复现预览，请沿用同一名单版本、预设、编号和比例。`review --action export` 会直接把入选原件复制到 `精选`，完整副本可能含 GPS 等元数据。

```text
fg render "D:/照片" -r trip -v 4 --preset wechat
fg render "D:/照片" -r trip -v 4 --preset wechat --apply
fg render "D:/照片" -r trip -v 4 --preset avatar --ids 7
fg render "D:/照片" -r trip -v 4 --preset xiaohongshu --ratio 3:4 --ids 7,3,1
fg review "D:/照片" -r trip -v 4 --action export
```

| 预设 | 用途与默认像素 | 选片与构图建议 |
|---|---|---|
| `grid9`、`wechat` | 九宫格、朋友圈，单张 1080×1080，拼图 3240×3240 | 满格时可将主图居中，兼顾相邻配色 |
| `avatar` | 头像 1080×1080 | 主体靠中心，检查圆形头像边缘 |
| `phone-wallpaper` | 手机壁纸 1080×1920 | 优先上方有时钟留白的照片 |
| `desktop-wallpaper` | 电脑壁纸 1920×1080 | 兼顾图标位置 |
| `xiaohongshu` | 小红书 1080×1440 | 以主题清晰的封面开头，再跟环境与细节 |
| `douyin` | 抖音竖图 1080×1920 | 主体远离底部和右边栏 |
| `instagram` | Instagram 1080×1350 | 首张突出主题，统一比例并交替景别 |

尺寸是项目建议值。未指定编号时，工具按推荐顺序或展示顺序取入选图。头像和两种壁纸默认取第一张，九宫格最多取 9 张并自动排列，不满时留空位，其他预设最多取 12 张。要落实上表的构图建议，可看图后用 `--ids` 指定入选编号和最终顺序。九宫格按从左到右、从上到下排列，其他预设每次最多指定 12 张。

`--ratio` 支持 1:4 到 4:1 的正整数比例，九宫格固定正方形。检查 `summary.crops` 里的截断和放大提示、`summary.skipped_selected` 及 `summary.empty_slots`。导出的 JPEG 路径见 `summary.files`，九宫格拼图另见 `summary.collage`。成品不带原件的 EXIF、GPS 或 XMP。

## 分类整理

`fg organize "D:/照片" -r trip -v 4 --by event --scope all` 默认预览清单。用户要求生成分类副本时加 `--apply`，工具将原件连同元数据复制到 `精选/相册`。按 `date`、`tag`、`style` 或 `event` 分类。标签和风格取首项。事件优先用观察记录中的事件名，其余按相机日期和超过 4 小时的间隔分组，缺少依据时归入未知。

默认范围为 `all`，指定 `--scope selected` 只整理入选项。用 `--ids` 可进一步限定处理范围。`--limit` 和 `--offset` 只控制返回的 `summary.plan` 分页，实际复制会处理整个指定范围。

## 清理与恢复

只在用户明确要求清理时使用。排除、未入选、低分或疑似闭眼都不代表用户要求清理。按预览的 `details.pending_ids` 和 `details.protected_ids` 列明候选和保护项，用 `review` 的 `--ids` 核对文件名。用户核对确认后，沿用同一名单版本和编号，用预览的 `summary.fingerprint` 替换示例中的 `FINGERPRINT`。恢复时将 `MANIFEST` 替换为清单文件名。

```text
fg cleanup "D:/照片" -r trip -v 4 --ids 8,12
fg cleanup "D:/照片" -r trip -v 4 --ids 8,12 --apply --confirm FINGERPRINT
fg restore "D:/照片" --manifest "MANIFEST"
fg restore "D:/照片" --manifest "MANIFEST" --apply
```

仅回收指定的可读且未入选原图，跨名单保护手动保留和换入项。核对 `details.recycled_ids`，保留 `summary.delete_manifest` 指向的清单和 `.flashgaze_deleted` 回收站。若 `summary.review_error`、`summary.audit_failed` 或 `details.blocked` 显示异常，报告已回收项和具体问题。审计写入失败时可能已有照片被回收。名单或指纹变化时需重新预览和核对，Skill 不提供强制清理选项。

`restore` 默认预览，加 `--apply` 才执行恢复。使用当前相册根目录中的原始清单，目标已存在时不会覆盖。检查 `details.failed` 了解未能恢复的原因。
