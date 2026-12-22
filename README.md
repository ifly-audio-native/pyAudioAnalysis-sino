# pyAudioAnalysis-sino

pyAudioAnalysis-sino 基于 [tyiannak/pyAudioAnalysis](https://github.com/tyiannak/pyAudioAnalysis/tree/3dd60a2e904d11465b7a27332d1f4ce69182fa93) 的 0.3.14 版本（`3dd60a2`），保留 `import pyAudioAnalysis` 和上游命令行入口，面向国产化软硬件环境开展跨平台兼容性验证。

## 移植验证团队

**iFLYTEK Audio Project Team** 负责跨平台兼容性验证和结果整理。上游项目由 Theodoros Giannakopoulos 开发，详见[上游原始说明](README_UPSTREAM.md)和[许可证](LICENSE.md)。

与上游基线相比，验证所用的代码包含分类指标零分母保护、HMM 对角协方差下限和固定的 KMeans 随机种子。外部数据目录可通过环境变量指定。

## 国产化背景

pyAudioAnalysis 是经典音频分析库，不是深度学习模型框架。其主要计算链路为“音频读取 → 短时/中时特征提取 → NumPy/SciPy 统计计算 → scikit-learn / hmmlearn 分类、分割与评估”。原生版本没有 CUDA、PyTorch 或 Triton 依赖，核心目标是验证原生 CPU 路径能否在不同国产 CPU、运行时和 Python 科学计算栈上稳定工作。

跨平台验证遵循以下原则。

- 保持上游 API、CLI 和数据处理语义，不引入专用 GPU 后端作为通过条件；
- 重点验证 `ShortTermFeatures`、`MidTermFeatures`、`audioSegmentation` 等计算热点在不同 CPU 架构和数值库上的兼容性；
- 将平台差异放在运行环境、依赖和测试配置中，避免破坏上游库的通用实现；
- 同时保留上游原始 README，便于对照变更和后续同步。

## 安装

```bash
git clone https://github.com/ifly-audio-native/pyAudioAnalysis-sino.git
cd pyAudioAnalysis-sino
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pip install pytest
```

建议每个平台使用独立 Python 虚拟环境，并使用与平台科学计算库匹配的 NumPy、SciPy、scikit-learn 和 hmmlearn 版本。库的基本用法和完整功能说明请参阅 [README_UPSTREAM.md](README_UPSTREAM.md) 及上游 Wiki。

## 国产化评估方案

验收以“同一源码提交 + 平台原生 CPU 环境 + 可复现测试数据”为基本单元，不将不同平台的运行时间或浮点实现差异直接作为功能失败条件。

| 层级 | 验证内容 | 通过标准 |
|---|---|---|
| 环境与安装 | Python、依赖导入、editable install、CLI 启动 | 依赖可导入，包可安装和调用 |
| 单元测试 | `pytests/` 中特征提取和分割测试 | pytest 全部通过 |
| 本地集成 | `cmd_test_00/01/04/05/07/08.sh` | 脚本返回码全部为 0 |
| 外部数据集成 | `cmd_test_02*`、`03`、`06`、`09`–`12_*`、`script_tests.py` | 脚本全部通过，日志无异常关键字 |
| 跨平台一致性 | 在 NVIDIA、昇腾、海光、寒武纪、摩尔线程、平头哥等平台重复上述检查 | 各平台单独记录结果，不以另一平台作为标准答案 |

## 原生测试方法

### 外部测试数据集

仅外部集成测试需要 `pyAudioAnalysisData`。单元测试和本地集成测试可直接使用随库数据。

安装 [Git LFS](https://git-lfs.com/) 后，在项目目录之外执行以下命令下载[公开数据集](http://dataset.audio-native.cn/datasets/opendataset/pyaudioanalysis-datasets.git)。

```bash
git lfs install
git clone http://dataset.audio-native.cn/datasets/opendataset/pyaudioanalysis-datasets.git
```

解压 `pyaudioanalysis-datasets/pyAudioAnalysisData.tar.gz`，将 `PYAUDIOANALYSIS_DATA_ROOT` 设为解压后 `pyAudioAnalysisData` 目录的绝对路径。该目录下应包含 `SM`、`radioFinal`、`pyAudioAnalysis` 和 `models` 等子目录。返回项目根目录后，按下方步骤运行测试。完整脚本清单见[测试说明](tests/README.md)。

### 直接运行

```bash
# 单元测试
(cd pytests && python -m pytest -q)

# 本地集成测试
# cmd_test_07.sh 从根目录的 models 读取模型。请在独立副本中准备此路径。
if [ ! -e models ]; then ln -s pyAudioAnalysis/data/models models; fi
cd tests
bash cmd_test_00.sh ..
bash cmd_test_01.sh ..
bash cmd_test_04.sh ..
bash cmd_test_05.sh ..
bash cmd_test_07.sh ..
bash cmd_test_08.sh ..

# 有外部数据集时，将下方示例路径替换为本地解压目录
export PYAUDIOANALYSIS_DATA_ROOT=/path/to/pyAudioAnalysisData
python script_tests.py
bash cmd_test_02.sh "$PYAUDIOANALYSIS_DATA_ROOT"
# 其余 cmd_test_02_B.sh、cmd_test_02_C.sh、cmd_test_03.sh、
# cmd_test_06.sh、cmd_test_09.sh、cmd_test_10.sh、cmd_test_11.sh、
# cmd_test_12_*.sh 以同样方式传入数据集根目录
```

### 使用标准 Docker 镜像

为避免宿主机依赖污染，原生验收使用 CPU 镜像，并在独立 worktree 中运行。

镜像按宿主机架构自动选择：

- amd64：`open-audio-native-registry.cn-beijing.cr.aliyuncs.com/hy_cnport/pyaudioanalysis-cpu-py39:linux-amd64`
- arm64：`open-audio-native-registry.cn-beijing.cr.aliyuncs.com/hy_cnport/pyaudioanalysis-cpu-py39:linux-arm64`

完整验收时应在目标平台执行并保留报告；不要在主 checkout 中安装依赖或直接运行会生成临时文件的外部脚本。

## 平台测试结果

以下表格记录最近一次可复现实机/容器验收。`4 passed` 表示当前上游 pytest 套件收集到的 4 个用例；本库是原生 CPU 实现，Docker 测试验证的是容器内 CPU 路径，不代表 GPU 加速结果。

| 平台 | 原生单元测试 | 本地集成测试 | 外部数据集成测试 | 结论 |
|---|---:|---:|---:|---|
| NVIDIA A40 | ✅ 4/4 | ✅ 6/6 | ✅ 15/15 | 当前平台测试通过 |
| 华为昇腾 910B | ✅ 4/4 | ✅ 6/6 | ✅ 15/15 | 当前平台测试通过 |
| 海光 BW1000 / C86 | ✅ 4/4 | ✅ 6/6 | ✅ 15/15 | 修复运行器路径问题后，当前平台测试通过 |
| 寒武纪 MLU590（Docker amd64） | ✅ 4/4 | ✅ 6/6 | ✅ 15/15 | Docker 原生单元、本地集成及外部数据集测试全部通过 |
| 摩尔线程 S5000 | ✅ 4/4 | ✅ 6/6 | ✅ 15/15 | 当前平台测试通过 |
| 阿里平头哥 | ✅ 4/4 | ✅ 6/6 | ✅ 15/15 | 当前平台测试通过 |

NVIDIA A40、华为昇腾 910B、摩尔线程 S5000 和阿里平头哥当前平台测试通过。寒武纪 MLU590 已完成 Docker 原生单元、本地集成和外部数据集集成测试，全部通过。

外部集成测试使用前文配置的本地数据目录。

## 结果说明

- pyAudioAnalysis 不依赖 CUDA/Triton；国产化验证关注原生 CPU 兼容性，而非 GPU 加速路径。
- 新增结果应同时记录源码提交、平台/CPU、Python 与关键依赖版本、测试命令、数据集版本、镜像 digest、通过/失败/跳过数量及报告路径。本次阿里平头哥（平头哥 ZW810E PPU 服务器，宿主 CPU 为 x86_64，Python 3.10.13、NumPy 1.25.2、SciPy 1.15.3、scikit-learn 1.7.2、hmmlearn 0.3.3，源码提交 `fc0ec09`，2026-09-28 实机原生执行）外部数据集测试未跳过任何脚本，14 个外部脚本和 `script_tests.py` 均返回 0。

## 上游与许可证

- 上游项目为 [tyiannak/pyAudioAnalysis](https://github.com/tyiannak/pyAudioAnalysis)，作者为 Theodoros Giannakopoulos。原始说明与引用方式见 [README_UPSTREAM.md](README_UPSTREAM.md)。
- 代码沿用 [Apache License 2.0](LICENSE.md)。音频样本和预训练模型来自[上游数据目录](https://github.com/tyiannak/pyAudioAnalysis/tree/3dd60a2e904d11465b7a27332d1f4ce69182fa93/pyAudioAnalysis/data)和[测试目录](https://github.com/tyiannak/pyAudioAnalysis/tree/3dd60a2e904d11465b7a27332d1f4ce69182fa93/pytests/test_data)。使用和再分发这些资料时，请核对其各自的许可条件。
- 跨平台验证由移植验证团队（iFLYTEK Audio Project Team）完成。验证与复现问题请提交到[本仓库的 Issues](https://github.com/ifly-audio-native/pyAudioAnalysis-sino/issues)。
