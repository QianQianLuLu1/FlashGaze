# FlashGaze 发布与远端验证

日常开发按改动选择检查，每项任务的验证累计不超过 120 秒。修复后只复跑失败项一次，计入同一时限。仅在用户明确要求时运行 `python -m tools.verify`、千图验收等高成本检查。详见 [AGENTS.md 第 4 节](../../AGENTS.md#日常开发的验收上限)。以下步骤供打包、演练和发布时按需查阅。

## 本地分发通用 Skill

1. 从仓库根目录运行 `python -m tools.package_skill` 或 `make skill`，默认输出到 `dist/`。ZIP 只有 `flashgaze/` 一个顶级目录，包含本地工具及参考资料。
2. 解压后进入技能目录，运行 `python -I scripts/fg.py --check` 检查依赖。缺少图片处理依赖时，可用 `python -I scripts/install.py` 创建隔离环境并安装。
3. 如需千图验收，在装有图片依赖的环境中，从仓库根运行 `python -I tools/verify_skill.py dist/flashgaze-<版本>.zip`，将 `<版本>` 替换为实际包版本。脚本使用合成图片和模拟标签，验证断点、观察覆盖率、配额、成品、分类副本、回收和恢复。真实视觉效果需另用宿主看图核对。
4. 核对输出目录中的 `SHA256SUMS-<版本>.txt`。自测报告可选。另附报告时，可将 `FlashGaze-<版本>-自测.md` 放在同一输出目录，重新运行打包命令更新清单。脚本收录该目录下文件名以 `flashgaze-<版本>` 开头的 ZIP、Markdown 和 wheel 文件，忽略大小写。

## 独立程序发布

本地构建 wheel 可使用 `python -m build --wheel`。Twine 只校验 Python 分发包。通用 ZIP、校验清单和可选报告单独交付，避免混入 PyPI 上传目录。上述本地操作均不会触发远程发布。

[发布工作流](../../.github/workflows/release.yml)有两种触发方式。Actions 中选择 **Run workflow** 只演练构建、快速测试和签名，即使取消勾选 `dry_run` 也不会发布。推送匹配的版本标签会启动正式发布。标签去掉 `v` 后应与 [`__version__`](../../flashgaze/__init__.py) 一致，`preflight` 在标签推送时检查这一点。

## 远端验证

核对候选提交时记录 SHA、事件、运行链接和各项结果。PR 的实际检出可能是合并提交，可另记 PR 源提交和比较基线。下面列出不同服务的核验方法。工作流定义和本地测试只能说明应执行的步骤，远端接收和签名状态仍需在对应服务核验。

| 核验项 | 证据及判断方法 |
|---|---|
| [主 CI](../../.github/workflows/ci.yml) | 对照变更范围检查静态检查、12 组主矩阵、两个 extras 任务及 Chromium 和 Firefox。核对覆盖率、快照差异和 JUnit，Python 3.12 在三种系统上分别记录首轮及独立复验。按事件核对 [PR 基准](../bench/README.md) 和安全审计，区分通过、失败和跳过。 |
| [依赖审计](../../.github/workflows/security.yml) | 检查已安装依赖的独立文本审计结果。在 `pip-audit-report` 中核对 JSON、诊断日志、文本和成功生成的 SARIF 2.1.0。无发现时结果列表可为空，输入仍要包含实际审计的依赖。开发依赖扫描仅供参考。 |
| Code Scanning | 同仓 PR、定时或手动运行中，查看上传结果、SARIF ID 和 GitHub 的 `pip-audit` 类别处理状态。外部 fork PR 跳过上传，仍可查报告产物。报告转换和上传失败不阻断文本审计。 |
| Codecov | 按目标提交、报告名和标记逐一确认服务端接收了 12 份主矩阵和 2 份 extras 报告。PR 使用源提交 SHA。外部 fork PR 和 Dependabot 跳过上传。OIDC 上传不阻塞 CI，覆盖率门槛由原生 CI 执行。详见[覆盖率治理](../extras-governance.md)。 |

## 手动演练的验收

1. 在 Release 工作流选择候选分支，核对运行的实际提交。`preflight`、`build` 和 `verify` 分别用 Python 3.12 的独立安装环境。`build` 与 `verify` 并行，`attest` 在构建成功后运行。
2. 查看 `build` 的 `twine check --strict dist/*` 结果。确认 wheel 和 sdist 都包含两份 BRISQUE 模型与 `flashgaze/py.typed`，从 wheel 在干净环境中安装后运行 `flashgaze --version` 核对版本。`verify` 只运行 `python -m pytest tests/ -m "not slow and not e2e and not golden" -q`。完整快照和浏览器结果另查主 CI。
3. 确认 `attest` 仅下载 `dist/`，不检出源码。这个目录没有依赖清单，`setup-python` 关闭 pip 缓存。CycloneDX 工具与安装 wheel 的虚拟环境分开，生成的 SBOM 应列出对应版本的 `flashgaze` 和运行时依赖。
4. 从同次运行下载 `dist` 和 `attestations`，核对 `attestations/provenance.sigstore.json`、`attestations/sbom.sigstore.json` 及 `sbom/flashgaze.sbom.cdx.json`。分别用 `gh attestation verify` 检查 wheel 和 sdist 的 SLSA 来源证明、CycloneDX 清单证明，限定仓库及 `release.yml` 签名工作流，核对提交与文件摘要。
5. 检查 `publish` 和 `github-release` 均为 `skipped`。本地打包和安装可复核包内容，GitHub OIDC 签发和证明入库需要本次远端运行的结果。

## 正式发布与失败处理

发布前核对[变更记录](../../CHANGELOG.md)的版本与实际发布日期。PyPI Trusted Publisher 使用仓库属主、仓库名和工作流文件名 `release.yml`，当前工作流的 Environment 留空。发布认证使用 OIDC。标签推送命令见[发布流程](../../README.md#发布流程)。

- `preflight`、`build`、`verify` 或 `attest` 失败会阻止上传。根据失败步骤检查版本、环境、测试或证明，再决定是否重跑。
- `publish` 失败时，先核对 PyPI 上已经存在的文件及摘要。同版本文件无法重复上传。确认尚未上传时可在修复后重试，部分上传时先确定缺少的产物及补救方案。
- PyPI 已发布而 `github-release` 失败时，单独重跑后者。发布完成后核对 PyPI 的来源证明和 GitHub Release 的分发包、两个 Sigstore 证明及 SBOM，确认标签、提交和文件摘要一致。
