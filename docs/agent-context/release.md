# FlashGaze 发布流程语义

> 本文件从 `AGENTS.md` §8 拆分而来，承载完整的发布流程细节。
> AGENTS.md 保留摘要与导航链接。

---

- **唯一真实发布路径**：推送版本标签 `git tag vx.y.z && git push origin vx.y.z`
- **手动触发（workflow_dispatch）**：恒为演练——构建 + 验证 + 证明生成，**不发布**
- **发布快集** `verify` 仅安装基础包与开发工具，排除 `slow`、`e2e`、`golden`。打标签前核对同一提交的主 CI 完整快照与浏览器结果，见 [AGENTS.md §7](../../AGENTS.md)。
- **发布认证**：PyPI Trusted Publishing（OIDC），无需仓库 Secret
  - **首次发布前需人工登记的 Trusted Publisher 三要素**：Owner `<repo owner>` / Repository `<repo name>` / **Workflow name `release.yml`**。
    Workflow name 填的是**文件名且必须带 `.yml`**（GitHub 官方 PyPI-OIDC 文档示例即 `release.yml`）；`.github/workflows/release.yml` 声明的显示名是 `name: Release`，PyPI **不比对显示名**，填成 `release` 或 `Release` 都会让 `publish` job 以 trusted-publisher 不匹配失败。Environment 留空。
- **供应链证明**：SLSA Build Provenance + CycloneDX SBOM（Sigstore 签名）
- **版本源**：`flashgaze/__init__.py::__version__`（标签必须与之一致，preflight 校验）
- **失败行为**：
  - preflight / build / verify / attest 失败 → 尚未发布。核对已经生成的构建产物与签名证明。
  - publish 失败 → 下游 Release 不创建，重跑整个工作流
  - github-release 失败 → PyPI 已发布，单独重跑 github-release job（幂等）


## 发布任务的环境边界

检出仓库后，`preflight` 使用公共安装动作的 `python-only`，`build` 只安装构建和检查工具，`verify` 使用 `dev` 运行快速子集。三者固定 Python 3.12。完整矩阵、八份快照的两轮执行和浏览器验证留在主 CI。

`attest` 只下载 `dist/`，不检出工作树。它直接调用 `actions/setup-python@v6`，关闭 pip 缓存。该动作在启用缓存时以 `requirements.txt` 或 `pyproject.toml` 计算键，单独下载分发包的目录没有这两份清单。SBOM 工具装在测试用虚拟环境之外，虚拟环境只安装 wheel 及其依赖。

## 手动演练的验收

1. 记录工作流链接和提交。核对 `build` 的 wheel、sdist、包内数据与安装版本，同时检查 `verify` 的快速测试结果。
2. 从同次运行下载 `dist` 和 `attestations`，保留 `attestations/provenance.sigstore.json`、`attestations/sbom.sigstore.json` 和 `sbom/flashgaze.sbom.cdx.json`。检查 CycloneDX 清单包含对应版本的 `flashgaze`。
3. 对两个分发文件分别用 `gh attestation verify` 核验来源与 SBOM 两种证明，限定仓库及 `release.yml` 签名工作流。核对两个证明中的文件摘要、来源提交及清单内容。确认 `publish` 和 `github-release` 均显示 `skipped`。

本地可验证打包、安装、清单及工作流条件。GitHub OIDC 签发和证明入库需要在有权限的手动运行中验证。正式发布的版本号、标签和 PyPI 配置参见[发布流程](../../README.md#发布流程)。
