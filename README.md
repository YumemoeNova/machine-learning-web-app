# 预测实验室 · MNIST 与 UFO

[在线手写数字识别](https://yumemoenova.github.io/machine-learning-web-app/) · [UFO 目击地预测](https://yumemoenova.github.io/machine-learning-web-app/#ufo) · [Docker 构建与测试记录](https://github.com/YumemoeNova/machine-learning-web-app/actions/workflows/docker.yml)

[![Docker Compose](https://github.com/YumemoeNova/machine-learning-web-app/actions/workflows/docker.yml/badge.svg)](https://github.com/YumemoeNova/machine-learning-web-app/actions/workflows/docker.yml)

在画布上写一个数字，观察卷积神经网络看到的 28 × 28 像素和十个类别的得分。切换到 UFO，输入时长、经纬度，查看随机森林对五个国家的预测。

<a id="docker"></a>
## 一条命令运行成品镜像

[GitHub Packages 镜像](https://github.com/users/YumemoeNova/packages/container/package/machine-learning-web-app) · [v1.0.0 离线包](https://github.com/YumemoeNova/machine-learning-web-app/releases/tag/v1.0.0) · [构建和发布日志](https://github.com/YumemoeNova/machine-learning-web-app/actions/runs/51710583785) · [公开下载验证](https://github.com/YumemoeNova/machine-learning-web-app/actions/workflows/verify-public.yml)

启动支持 Linux 容器的 Docker Desktop 或 Docker Engine，在 PowerShell、终端或命令提示符运行下方命令。首次运行会自动下载镜像。无需登录 GitHub、克隆仓库、安装 Python 或自行构建。

```sh
docker run --rm -p 127.0.0.1:8501:8501 ghcr.io/yumemoenova/machine-learning-web-app:v1.0.0
```

看到启动提示后，打开 **[http://127.0.0.1:8501](http://127.0.0.1:8501)**。先在画布上写一个数字，再点「目击报告 · UFO」，选择悉尼并点击「预测国家」。在终端按 Ctrl+C 停止。容器随后自动移除，下载好的镜像会保留。

- 镜像内置两个 ONNX 模型。默认启动一个容器，同时运行 Streamlit 和 FastAPI，外部仅通过本机回环地址访问网页。
- 如果 8501 已占用，将端口参数改成 `-p 127.0.0.1:18501:8501`，浏览器改用 http://127.0.0.1:18501 。
- 如需演示 API，在镜像名之前另加 `-p 127.0.0.1:8000:8000`，再打开 [Swagger UI](http://127.0.0.1:8000/docs)。
- 作业复现推荐固定的 `v1.0.0`。需要最新构建时将标签改成 `latest`，同时在 `docker run` 后加入 `--pull=always`。

### 网络受限时使用离线镜像

在可下载 GitHub Releases 的电脑上获取对应文件，拷到目标电脑，无需解压。校验文件与镜像包位于同一 [Release](https://github.com/YumemoeNova/machine-learning-web-app/releases/tag/v1.0.0)。

| 电脑架构 | 镜像下载 | 在下载目录中执行 |
| --- | --- | --- |
| Intel / AMD 64 位 | [ml-web-amd64.tar.gz](https://github.com/YumemoeNova/machine-learning-web-app/releases/download/v1.0.0/ml-web-amd64.tar.gz) | `docker load -i ml-web-amd64.tar.gz` |
| Apple 芯片 / ARM64 | [ml-web-arm64.tar.gz](https://github.com/YumemoeNova/machine-learning-web-app/releases/download/v1.0.0/ml-web-arm64.tar.gz) | `docker load -i ml-web-arm64.tar.gz` |

导入后启动本地镜像，浏览器访问地址与上方相同。

```sh
docker run --pull never --rm -p 127.0.0.1:8501:8501 course-local:1
```

### 自动发布与验证

主分支的构建配置、应用代码、依赖或模型更新后，[发布工作流](.github/workflows/docker.yml) 在原生 AMD64 和 ARM64 运行器上测试 Compose 和单容器启动方式。两边均成功后发布多架构 `latest` 和 `sha-<完整提交号>`。如需新版本，在新提交上创建 `v主版本.次版本.修订号` 格式的 Git 标签，将主分支与标签同时推送。若主分支已经推送，推送标签后从 Actions 手动运行主分支的 Docker Compose 工作流。版本发布会将离线镜像和 SHA-256 校验文件附到 GitHub Releases。

[下载验证工作流](.github/workflows/verify-public.yml) 在发布工作流成功后自动匿名拉取最新镜像。也可手动指定版本，额外验证离线包下载、校验、导入和两种模型的接口。


## 其他运行方式

| 运行方式 | 页面与推理 | 适用场景 |
| --- | --- | --- |
| [GitHub Pages](https://yumemoenova.github.io/machine-learning-web-app/) | JavaScript 直接在浏览器内计算，无需安装依赖 | 在线试用、手机书写 |
| [Docker Compose](#从源码构建并运行-docker-compose) | Streamlit 前端、FastAPI 与 Uvicorn 后端，使用 ONNX Runtime | 复现完整的前后端部署 |
| Windows | 同一套 Python 应用，通过启动脚本运行 | 本机演示、调试 |

## 从源码构建并运行 Docker Compose

安装并启动 Docker Engine 和 Compose v2 后，在终端执行以下命令。首次构建需要联网，无需 GPU。

```sh
git clone https://github.com/YumemoeNova/machine-learning-web-app.git
cd machine-learning-web-app
docker compose build api
docker compose up -d --no-build --pull never --wait
docker compose ps
```

打开 [Streamlit](http://127.0.0.1:8501) 或 [FastAPI 交互文档](http://127.0.0.1:8000/docs)。默认仅绑定本机端口。如端口已被原生应用占用，可先关闭原生服务，或按下方第 11–12 步改用备用端口。

在 Bash 中运行 `docker compose exec -T web python -B - < test_api.py`。在 PowerShell 中运行 `Get-Content -Raw test_api.py | docker compose exec -T web python -B -`。测试从前端容器调用后端，覆盖两个模型和异常输入。使用 `docker compose down` 停止并移除容器。仓库中的 [GitHub Actions 工作流](.github/workflows/docker.yml) 也会自动完成构建、启动、测试和清理。

## GitHub Pages

公开网站从 main 分支的 `docs/` 发布。画布支持鼠标、触控、撤销和清空。网页仅下载静态文件，笔迹和坐标留在浏览器中，不依赖用户电脑上的服务。两个版本共用训练权重。网页按面积缩小笔迹，Python 版使用 Lanczos 重采样，边缘像素和预测分数可能略有差异。

[export_web.py](export_web.py) 从固定结构的 ONNX 模型提取卷积权重和森林节点。若重新训练，在训练环境中执行 `python export_web.py`，一并提交 `models/` 与 `docs/` 中更新的模型文件。修改网络结构时需同步更新导出器和 [浏览器推理代码](docs/model.js)。本地预览可运行 `python -m http.server 8080 --bind 127.0.0.1 --directory docs` 并访问 http://127.0.0.1:8080 。

## Windows 本地部署


在 Windows 上双击 `start.cmd`，打开 [本地页面](http://127.0.0.1:8501)。同一页面有两个标签页。服务已运行时直接打开网址即可。双击 `stop.cmd` 可停止本目录启动的服务，也可在启动窗口按 Ctrl+C。

- **手写数字**　在深色画布上写一个数字，抬笔后查看预测、28 × 28 模型输入和十类得分。工具栏支持撤销、重做、清空。一次只写一个数字。
- **目击报告**　选取城市或输入秒数、纬度、经度。点击「预测国家」。选择悉尼应出现澳大利亚，选择伦敦应出现英国。
- **接口文档**　[Swagger UI](http://127.0.0.1:8000/docs) 可交互测试，[健康检查](http://127.0.0.1:8000/health) 确认两个模型均已加载。

仓库包含两个已训练模型。安装 Python 3.12 后运行 `start.cmd`，首次启动会创建独立的 `.venv` 并联网安装依赖。安装完成后可离线推理。原始课程仓库仅在重训 UFO 时需要，也可以通过 UFO_CSV 指向单独的数据文件。

## 按课程顺序复现

参考 [lundechen 的课程仓库](https://gitee.com/lundechen/machine_learning_web_app)（提交 816de08，MIT）及同级目录 `data_engineering_master_2026_fall/session-7`。下面是配套代码的实作步骤。视频链接供对照，不代表观看记录。云端部署不在本地实验范围内。

### 1 · [Get Inspired](https://www.bilibili.com/video/BV1244y1J7C7/)

先在左上角写一个小数字，再在画布中间写同一个大数字。对照右侧预览，观察原图尺寸、笔迹位置如何影响输入。再切到 UFO 页面，保持时长不变，只切换坐标，比较国家得分。

### 2 · [Jupyter 训练](https://www.bilibili.com/video/BV1Ri4y117Qh/)

`MNIST.ipynb`、`UFO.ipynb` 都已执行，包含数据检查、训练输出、评估和 ONNX 导出核验。用 VS Code 或 Jupyter 打开即可查看。重训会覆盖 `models` 中对应的文件，请先停止服务，再在本目录 PowerShell 运行下列命令。独立的训练环境仅在重训时需要。

```powershell
py -3.12 -m venv .train
.\.train\Scripts\python.exe -m pip install --no-cache-dir -r requirements-train.txt
.\.train\Scripts\python.exe -m notebook
```

选择训练环境的 Python 内核，从上到下运行两个笔记本。MNIST 默认从 Keras 数据源和 Gitee 读取数据与原模型并检查 SHA-256，临时下载随即清理。离线可分别设置环境变量 `MNIST_NPZ` 和 `BASELINE_H5` 指向完整的 mnist.npz 和原版 mnist.hdf5。UFO 默认读取同级仓库的 `session-7/data/ufos.csv`，也可用 `UFO_CSV` 指定路径。训练按可用设备选择 CUDA 或 CPU，跨设备重复训练的末位结果可能变化。

### 3 · [Streamlit 直接调用模型](https://www.bilibili.com/video/BV1Ju411R7Gy/)

先单独验证模型，无须启动后端。使用备用端口以便与正式页面对照。

```powershell
.\.venv\Scripts\python.exe -B -m streamlit run streamlit_app.py --server.port=8502 -- --direct
```

打开 http://127.0.0.1:8502 ，页面底部显示「直接读取本地模型」。演示结束后按 Ctrl+C。

### 4 · [前后端架构](https://www.bilibili.com/video/BV1RS4y1r79Q/)

浏览器 → Streamlit（8501）→ HTTP → Uvicorn / FastAPI（8000）→ ONNX Runtime CPU → JSON → 得分图。Streamlit 在服务端向 API 发请求。常规模式下前端不加载权重。画布和表单数据不写入项目文件。

### 5 · [后端与 Uvicorn](https://www.bilibili.com/video/BV1aP4y1F7xs/)

若已通过启动脚本运行，跳至第 7 步。手动运行时在第一个 PowerShell 窗口执行以下命令。

```powershell
.\.venv\Scripts\python.exe -B -m uvicorn backend:app --host 127.0.0.1 --port 8000
```

| 请求 | 输入 | 返回 |
|---|---|---|
| GET /health | 无 | 服务状态和已加载模型名 |
| POST /mnist/predict 或原版 /predict | multipart 文件字段 img，PNG 或 JPEG，至多 2 MiB | result、按 0–9 排序的 percent、preview |
| POST /ufo/predict | JSON 中的 seconds、latitude、longitude | 国家名称、两字母代码、五类得分 |

### 6 · [前端与 Streamlit](https://www.bilibili.com/video/BV1Lb4y1t7LK/)

在第二个 PowerShell 窗口启动。沿用课件的 `streamlit-drawable-canvas`，以纯色背景避开旧组件的背景图片接口兼容问题。

```powershell
.\.venv\Scripts\python.exe -B -m streamlit run streamlit_app.py --server.port=8501
```

### 7 · [本地演示与测试](https://www.bilibili.com/video/BV1vR4y1V7Gn/)

```powershell
$record = @{seconds=20; latitude=51.51; longitude=-0.13} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ufo/predict -Body $record -ContentType application/json
.\.venv\Scripts\python.exe -B test_api.py
```

伦敦示例返回 gb。五组测试覆盖健康检查、正反色数字与旧路由、空白或非法图片、五国坐标、越界及多余字段。实际在 Windows 和 Docker 上均已通过。另在浏览器内用鼠标模拟路径逐一绘制 0–9，清空后再写下一个，两套部署均正确识别这十个固定样例。

### 11–12 · [Docker 基础](https://www.bilibili.com/video/BV1kL4y1g7Xd/)与[容器部署](https://www.bilibili.com/video/BV1wL411T7VB/)

本地实验使用 Dockerfile 构建一个镜像，Compose 启动 api 和 web 两个容器。两者共享网络命名空间，web 用 127.0.0.1 调用 api，两个发布端口都只绑定宿主机回环地址。web 的健康检查同时访问页面和后端。构建上下文仅包含运行依赖、代码、配置和模型。

在已启动 Docker Engine 且具有 Compose v2 的环境执行。下例用备用端口，允许 Windows 原生服务同时运行。本机验证使用临时 WSL Docker Engine 27.5.1 和 Compose 2.35.1，验证后已停止并清理，未在 Windows 安装 Docker Desktop。

```powershell
$env:API_PORT = "18000"
$env:WEB_PORT = "18501"
docker compose config --quiet
docker compose build api
docker compose up -d --no-build --pull never --wait
docker compose ps
$env:API_URL = "http://127.0.0.1:18000"
.\.venv\Scripts\python.exe -B test_api.py
Remove-Item Env:API_URL
```

打开 http://127.0.0.1:18501 进行演示。可用 `docker compose logs --tail 30` 查看最近日志。结束后在同一窗口运行 `docker compose down`，如无需复用镜像可执行 `docker image rm course-local:1`。不指定端口变量时使用 8000 和 8501，应先停止原生服务。

<a id="results"></a>
## 实验结果

### MNIST

原始网络将 784 个像素展开后接 392 个隐藏单元。课程训练时除以 255，原后端解码后直接传入字节值，且前端把整幅画布缩到 28 × 28。比较时给原权重也提供 0–1 输入，避免把尺度错误算成新模型的优势。

新网络采用三组卷积、批归一化、池化和 Dropout。训练时随机旋转、倾斜、平移、缩放、改变笔画粗细。6 万张训练图中 5,000 张留作验证，共训练 12 轮，按验证准确率选出第 10 轮。标准测试集始终独立。部署时按墨迹边界裁剪，等比缩至长边 20 像素，再按重心放入 28 × 28 输入，拒绝空白图或极小笔迹。

| 测试方式 | 课程全连接网络 | 新卷积网络 |
|---|---:|---:|
| 标准测试图 10,000 张，原始居中输入 | 97.74% | **99.59%** |
| 模拟画布 2,000 张，整图直接缩放 | 28.40% | 80.30% |
| 同一批画布，先裁剪和居中 | 93.05% | **98.50%** |

标准测试集错分从 226 张降到 41 张。模拟画布由测试图随机缩放、偏移并对部分样本加粗生成，刻意覆盖偏离中心和写得较小的情形。新模型单独加上裁剪与居中后提高 18.20 个百分点。在同样的居中输入下，换用卷积网络提高 5.45 个百分点。模拟测试不能估计真实使用者的准确率。连写多个数字、断笔或特殊写法仍可能误判，分数也可能过于自信。

### UFO

沿用 session-7 的国家标签和特征顺序。80,332 条报告筛选后剩 25,863 条，时长限定 1–60 秒，纬度范围为 −90 至 90，经度为 −180 至 180。分层随机划分后训练 20,690 条，测试 5,173 条。用训练数据重新拟合模型，不依赖旧版 pickle。

| 模型 | 准确率 | 各类召回率平均值 |
|---|---:|---:|
| 标准化逻辑回归 | 96.15% | 67.00% |
| 随机森林，72 棵树 | **99.86%** | **99.60%** |

导出后随机森林在测试集上的标签与训练框架完全一致。地理坐标本身已能强烈指示国家，同一地点也可能同时出现在训练集与测试集。德国测试样本只有 8 条。模型只能在澳大利亚、加拿大、德国、英国、美国中选一类，不能判断报告真伪或预测未来事件。
