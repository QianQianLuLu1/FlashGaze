# BRISQUE 噪点评分模型

FlashGaze 用 OpenCV 的 BRISQUE 模型估计图像质量。噪点评分默认关闭。启用 `--enable-noise` 后，FlashGaze 将原始分转换为 0–100 的 `noise` 分数，分数越高表示质量越好。

模型文件随源码和安装包分发。运行还需要提供 `cv2.quality.QualityBRISQUE` 的 `opencv-contrib-python-headless`。从仓库根目录安装可选依赖并检查环境。

```bash
python -m pip install -e ".[cv-enhanced]"
flashgaze --check
```

查看 JSON 的 `details.checks["cv-enhanced"]`。值为 `true` 表示能找到 BRISQUE 接口和一对本地模型文件。预检不会联网或尝试加载模型。用测试图片运行 `flashgaze score <图片目录> --no-vlm --enable-noise --json`，检查 `images` 中的 `noise` 数值和错误信息，可进一步验证实际评分。

## 本地模型与下载顺序

| 文件 | 用途 | 官方文件字节数 |
|---|---|---:|
| `brisque_model_live.yml` | BRISQUE SVR 模型 | 567815 |
| `brisque_range_live.yml` | 36 个特征的归一化范围 | 1356 |

1. 在已安装的 `flashgaze.models` 包下查找 `brisque/`。可用以下命令定位。
   ```bash
   python -c "from importlib.resources import files; print(files('flashgaze.models') / 'brisque')"
   ```
2. 如果这两个文件在包内不齐全，检查 `~/.cache/flashgaze/brisque/`。两个文件要在同一目录内。
3. 两处都没有完整模型时，**默认不联网**。只有设置环境变量 `FLASHGAZE_BRISQUE_ALLOW_DOWNLOAD=1`（也接受 `true`、`yes`、`on`）才尝试下载缺失文件。程序先尝试包目录，普通下载或写入失败时再尝试用户缓存目录，已有文件会跳过。

缺少 OpenCV 接口、缺少模型、普通下载失败或初始化失败时，程序发出警告并继续其他维度的评分，JSON 中的 `noise` 为 `null`。单张图片的计算结果非有限时也会返回 `null`。修复模型或依赖后请重新启动进程，避免复用已缓存的失败状态。

## 手动补齐模型

从 [OpenCV 官方样例目录](https://github.com/opencv/opencv_contrib/tree/master/modules/quality/samples)获取模型。先保存到独立空目录并校验下载的原始字节，确认匹配后再将两个文件一起放入用户缓存目录。下面是 Bash 示例。

```bash
BASE=https://raw.githubusercontent.com/opencv/opencv_contrib/master/modules/quality/samples
curl -fLO "$BASE/brisque_model_live.yml"
curl -fLO "$BASE/brisque_range_live.yml"
sha256sum brisque_model_live.yml brisque_range_live.yml
```

macOS 可用 `shasum -a 256 brisque_model_live.yml brisque_range_live.yml`，PowerShell 可用 `Get-FileHash -Algorithm SHA256 -LiteralPath brisque_model_live.yml,brisque_range_live.yml`。

将结果与 [cv_engine.py](../../core/cv_engine.py) 中的 `_BRISQUE_SHA256` 比对。Git 在 Windows 检出时可能将 LF 转换为 CRLF，导致工作副本的字节数和哈希变化。核对上游文件时使用原始下载内容。运行时只对新下载的文件执行哈希校验，已存在的本地文件不会自动重验。

## 完整性校验失败（供应链信号，不降级）

自动下载时依次检查 HTTP 响应、10 MiB 大小上限、`%YAML` 文件头和 SHA256。若哈希不符，程序抛出 `BrisqueIntegrityError`，拒绝写入该文件并停止本次评分。CLI 记录“模型完整性校验失败”并返回 `IMAGE_ERROR`（4）。

遇到此错误时，保留日志中的来源 URL、期望值、实际值和字节数。比对受信任的上游版本与本地记录，核实上游模型变更及来源后，再由维护者同步更新随包文件、`_BRISQUE_SHA256` 和字节数说明。可用 `python -m pytest tests/test_cv_engine.py tests/test_noise.py` 复验下载保护和真实模型加载。缺少 contrib 接口或包内模型时，真实模型测试会跳过。

## 来源与许可

模型来自 [opencv/opencv_contrib](https://github.com/opencv/opencv_contrib) 的 `modules/quality/samples/`，上游采用 [Apache License 2.0](https://github.com/opencv/opencv_contrib/blob/master/LICENSE)。FlashGaze 自身采用 MIT 许可。
