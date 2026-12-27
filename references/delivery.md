# 生成成品、分类与恢复

## 分享图或原件

先在当前复选名单上预览，读取 `summary.preview` 并用宿主查看。按用户明确的成品要求复用同一版本、预设、编号和比例，加 `--apply` 才会在 `精选/成品` 新建文件夹。先看、不导出时停在预览。只要求完整副本时用 `review --action export`，复制到 `精选`。完整副本可能含 GPS 等元数据。

```text
fg render "D:/照片" -r trip -v 4 --preset wechat
fg render "D:/照片" -r trip -v 4 --preset wechat --apply
fg render "D:/照片" -r trip -v 4 --preset avatar --ids 7
fg render "D:/照片" -r trip -v 4 --preset xiaohongshu --ratio 3:4 --ids 7,3,1
fg review "D:/照片" -r trip -v 4 --action export
```

| 预设 | 用途与默认像素 | 选片与排序 |
|---|---|---|
| `grid9`、`wechat` | 九宫格、朋友圈，单张 1080×1080，拼图 3240×3240 | 选最多 9 张，满格主图居中，兼顾相邻配色，缺额保留空位 |
| `avatar` | 头像 1080×1080 | 默认第一张，主体靠中心并检查圆形头像边缘 |
| `phone-wallpaper` | 手机壁纸 1080×1920 | 默认第一张，优先上方有时钟留白的照片 |
| `desktop-wallpaper` | 电脑壁纸 1920×1080 | 默认第一张，兼顾图标位置 |
| `xiaohongshu` | 小红书 1080×1440 | 以主题清晰的封面开头，再跟环境与细节 |
| `douyin` | 抖音竖图 1080×1920 | 主体远离底部和右边栏 |
| `instagram` | Instagram 1080×1350 | 首张突出主题，统一比例并交替景别 |

平台尺寸是项目的建议值。需要针对用途选片时先比较候选，再按实际主题选择已入选的编号。显式 `--ids` 表示从左到右、从上到下的最终顺序，覆盖自动排列。非九宫格一次至多 12 张，更多照片分批指定编号。`--ratio` 支持 1:4 到 4:1，九宫格固定正方形。复核 `crops` 里的截断和放大提示、`skipped_selected` 及 `empty_slots`。输出为独立 JPEG，拼图另见 `collage`。不带原件的 EXIF、GPS 或 XMP。不要代发到平台。

## 分类整理

`fg organize "D:/照片" -r trip -v 4 --by event --scope all` 生成清单，确认后加 `--apply`。按 `date`、`tag`、`style` 或 `event` 分类，指定 `--scope selected` 只整理入选项。按事件优先使用看图确认的事件名，其余按相机日期和超过 4 小时的间隔分组。缺少依据的照片归入未知。文件按原始字节复制到 `精选/相册`，不移动原件。`--limit` 和 `--offset` 仅调整返回页数。如只想处理部分照片，指定 `--ids`。

## 清理与恢复

只在用户明确要求清理时使用。排除、未入选、瑕疵、分低或疑似闭眼都不能替代用户的清理指令。先列明指定的编号、文件名、保护项和范围，等用户明确确认后才应用同一份预览。

```text
fg cleanup "D:/照片" -r trip -v 4 --ids 8,12
fg cleanup "D:/照片" -r trip -v 4 --ids 8,12 --apply --confirm <预览中的fingerprint>
fg restore "D:/照片" --manifest <清单文件名>
fg restore "D:/照片" --manifest <清单文件名> --apply
```

仅回收指定的未入选原图，跨名单保护手动保留和换入项。保留 `summary.delete_manifest` 指向的清单和 `.flashgaze_deleted` 回收站。出现 `review_error`、`audit_failed`、`blocked` 或版本冲突时停止并报告，勿自动重试或强制绕过。恢复同样先预览，只还原当前相册的真实清单，目标已存在时不覆盖。
