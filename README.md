# PCB 工程资料解析 R18 · 交付与验收

适用于 PCB 工程部接单读图。将同一订单的 Altium Designer、CAD、PDF 资料转换为可追溯 JSON，保留标注、尺寸、Notes、标题栏、技术要求、层叠与表格行列。可按出处核查疑点，不推断生产要求，不处理手写及邮件，不自动放行生产。

**仓库包含完整交付包和可独立读取的核验材料。** [交付分卷](delivery/) 内有 Windows 程序、源码、运行环境、文档及样例。[文件清单](contents.tsv) 省略随附运行库的逐文件列表。公开样例、标准答案、程序输出和验证脚本无需密码即可检查。源代码与可执行程序随订单加密交付，密码见平台交付正文。

## 1. 工具、源码、安装与一条命令解析

下载仓库 ZIP 并解压，或 git clone 本仓库。在仓库根目录运行 Python 3.10+ 的 `python restore.py`，按顺序合并 4 个分卷并验证 SHA-256。没有 Python 时可在 Windows cmd 执行下列命令。

```bat
copy /b delivery\R18.zip.001+delivery\R18.zip.002+delivery\R18.zip.003+delivery\R18.zip.004 PCB-Parser-R18.zip
```

外层文件 SHA-256 为 `830f19c4552d0f35aa1f591e0bf8be5b5ff8c5e94eafd579a5aa01b7f1b8a327`。用 7-Zip 或 WinRAR 和订单密码解压，再将 PCB-R18-Windows.zip 完整解压至短路径。Windows x64，无需 CAD、Altium、云账号、API 密钥或另装运行环境。双击“01 可执行程序/打开订单核对.exe”。02 源码包含 cli.py、desk.py、各格式解析器、AI 接口及 requirements.txt。04 交付说明和 05 使用说明包含边界、安装、操作与开发指南。

在解压后的 PCB订单解析_R18 根目录打开 PowerShell，执行一行即可解析一份订单。将输入改为自己的文件夹、单文件或 ZIP，输出放在订单目录外。

```powershell
& './01 可执行程序/程序文件/python.exe' -E -s -B './01 可执行程序/程序文件/cli.py' './03 样例与核验/核对样例/02 主板' './result.json'
```

实测此例 1 个文件、135 条记录、0 条区域提示，items 与仓库保存结果逐条相同。

## 2. 三类输入与验收入口

|输入|样例目录|首次输出|需复核|
|---|---|---:|---:|
|DXF 可见模型空间|01–08、15–18|1018|0|
|Altium PcbDoc + 配套 PrjPcb|10、14|500|0|
|含可选文字的制造 PDF|09、11、13|1053|66|
|仅光栅图像的模拟扫描 PDF|12、19、20|863|75|

[样例文件](evidence/核对样例/) · [来源、修改和哈希](evidence/样例来源.json) · [逐文件统计](evidence/逐文件统计.json)。17 份公开原件加 3 份由其中制造图生成的 216 dpi 扫描副本，不冒充实物扫描。两个参数文件不额外计数。样例及派生摘录署名 Framework Computer Inc（CC BY 4.0）和 Luxonis（MIT），许可见 evidence 目录。

## 3. JSON 输出及表格

[原始结果](evidence/原始结果/) 含 files、items、unparsed。以下为主板样例首条的必需字段摘录。

```json
{"quote":"A","source":{"file":"fw_main_pcb_generic_2_w_fan_2.dxf","layer":"0","xyz":[53.4215246637,26.3094170404,0.0],"handle":"59C"},"status":"confirmed","type":"text","content":"A"}
```

source 记录文件、页码或图层及可用位置。PDF 使用 page 和 bbox，CAD 使用图层和对象坐标，AD 另有流偏移。type 取 text、table、layer_info。表格 content 为行列数组。例见 [BW2098POE.PDF 第 2 页的第 218 条](evidence/原始结果/BW2098POE.PDF.json)。全组 71 张表，56 个特殊孔标按行绑定 source.symbol_images，原图见 [表格明细](evidence/PDF桌面明细.xlsx)。

## 4. 人工核验标准、指标及可复现实测

[标准结果](evidence/标准结果/) 20 份，由人工检查、模型辅助补核并经人工审阅定标。[逐条核验](evidence/逐条核验.json) · [实测日志](verification.txt) · [验收摘要](evidence/验收摘要.json)。

依据本组可读内容及审定基准，已知漏检 0 条，确定项误读 0 / 3293，需复核 141 / 3434 = 4.11%。7 条普通排版空格差异保留待核。首判以 CLI 为准，桌面另重建 3 张表。核验并不证明基准以外不存在遗漏。

在仓库根目录执行 `python verify.py` 即可离线复核样例哈希、输出字段、位置、行列、内容及状态统计。仅依赖 Python 标准库。实测 missing、extra、wrong_confirmed、wrong_needs_review 均为 0。核验器按同一版本的 ID 和出处比较，忽略不改变数字边界的普通空格，保留大小写和标点。

如需从原件重新解析，执行以下命令，路径分别为解压目录和全新输出目录。此过程会实际启动订单包内的解析器，扫描件耗时较长。

```powershell
python rerun.py 'D:\PCB\PCB订单解析_R18' 'D:\PCB\new-results'
```

## 5. 未能解析清单及边界证据

[未能解析与检查提示](evidence/未能解析与检查提示.json) 共 477 条，含文件、位置和原因。可见性、符号、表格、几何差异等区域提示与条目复核率分列。BW2098POE 第 3 页末行越过页面底边。原生 PDF 从文字层恢复 7 列，[扫描副本底边](evidence/第3页底边.png) 缺少完整像素，记录 1 处源文件限制，不计作扫描成功。几何值与标注有差异时保留图面值并单列提示。

## 6. 实施依赖及不支持的情况

- Python 3.10 x64、Tk、XlsxWriter。默认本地处理，客户可按 05 使用说明/AI接口.md 选用 Agent 文件交换或兼容 Chat Completions 的服务。可先离线回放，无需外发订单。
- CAD 使用 ezdxf，DWG 另经 LibreDWG 0.15 转换。计分为 DXF；不保证外部参照、代理实体和布局视口完整还原。
- AD 使用 olefile。单独读取板文件缺少项目动态参数时保留待核。预览不等于完整板图，部分可见性、尺寸投影需对照原软件。
- PDF 使用 pdfplumber、pdfminer.six、pypdfium2、OpenCV、Pillow、NumPy、RapidOCR、ONNX Runtime、PaddleOCR PP-OCRv4 和 Tesseract 英文复读。低清、裁切、弱线或密集重叠内容可能需要人工核查。

## 7. 其他资料抽查

先以客户原件独立标注可见文字、尺寸、表格行列和位置，再用第 1 节命令保存未经修改的首次输出。按文件、页或图层、位置逐条对齐，核查单位、标点及符号。分别统计可读但漏掉的条数、confirmed 中读错的条数、needs_review 占全部 items 的比例。前两项验收目标为 0，第三项按实际报告。区域提示另查，不能抵消漏检。其他设计需独立建立标准，不能拿本仓库样例的结果替代。
