# LabelVLA 数据标注平台

LabelVLA 用来管理和标注机器人数据，支持 LeRobot v2.x / v3.0 格式。基于 LabelVLA 和 LeRobot Studio 开发，提供多相机视频播放、动作片段划分、文本描述、目标框和 SAM 辅助分割。平台采用单用户模式，无需登录和账号管理。

任务按流程完成人工标注、验收和发布。标注完成后查看视频，通过后继续后面的节点；有问题就打回重标。发布任务时自动创建 output 版本副本，后续标注和保存直接写入该版本；验收通过后锁定，保留旧版本。

[使用指南（截图 + 录屏）](tutorial/site/index.html) · [部署文档](docs/deployment.md) · [GitHub 源码](https://github.com/KunKunXiang/labelvla)

![LabelVLA 标注工作台](docs/images/studio.jpg)

## 视频介绍

以下视频约 40 秒，依次展示数据管理、标注、审核和版本保存流程，包含界面截图与 Studio 实际播放片段，无配音。视频录制于旧版本，其中的登录和负责人选择界面已移除。

[![点击播放平台介绍](docs/videos/overview-poster.jpg)](docs/videos/labelvla-overview.mp4)

[打开或下载视频（MP4，约 0.5 MB）](docs/videos/labelvla-overview.mp4)

## 主要功能

| 功能 | 说明 |
| --- | --- |
| 单用户模式 | 无需登录和账号管理，打开后直接使用全部功能 |
| 数据管理 | 查看数据集的条数、时长、容量、相机和标注进度，用机器人标签区分来源 |
| Studio 标注 | 播放视频、逐帧查看、划分动作片段，填写描述和标注目标 |
| SAM 分割 | 点选目标后进行分割与传播跟踪，需要单独部署 SAM 服务 |
| 任务流程 | 创建任务时选择并编辑流程节点，记录节点状态与操作历史 |
| 人工质检 | 查看视频，确认通过或打回重标 |
| 规则扫描 | 检查缺框、框出界、面积突变和轮廓缺失等问题 |
| 跳过数据 | 不可用的 Episode 可确认跳过，保留原文件和已有标注，也可恢复 |
| 版本保存 | 视频、Parquet、元数据和标注一起复制，每个版本独立保存 |

## SAM 3.1 辅助标注

SAM 用来辅助分割和跟踪目标，操作入口在 Studio 右侧的“SAM 智能分割跟踪”。

1. 先在时间轴中选择要标注的动作片段。
2. 点击“SAM 点选分割”，选择相机。首次使用会上传视频并建立会话。
3. 在画面中点击目标；选多了可以按住 Shift 点击背景，继续修正。
4. 点击“传播跟踪”，在当前片段内生成逐帧目标框和轨迹。
5. 等轮廓保存完成后，按 `Ctrl/⌘+S` 保存标注。刷新后再检查框和轮廓是否保留。

SAM 推理服务独立部署，不包含在平台镜像内。部署时通过环境变量 `SAM_BASE` 指定服务地址，例如 `SAM_BASE=http://127.0.0.1:8310`；未配置时 SAM 相关接口会提示未配置。当前介绍视频展示了操作入口，还没有演示完整的分割和传播过程。

## 使用流程

1. 将 LeRobot 数据集放入数据目录，按机器人设置标签。
2. 新建任务，选择数据集。
3. 在 Studio 中标注动作片段和目标，完成后提交。
4. 查看视频，验收通过后继续；打回后重新标注。
5. 打包并发布新版本，保存完整数据包和文件校验清单。

`V1.0`、`V2.0` 表示发布顺序。新版本不会覆盖旧版本，但 V1.0 不一定是采集原始数据，原始数据保留在 data；任务版本保存到 output/数据集名/数据集名vN。

## 页面截图

### 数据管理

名称后面显示机器人标签，点击名称查看数据，已有标签可直接选用。

![数据管理](docs/images/datasets.jpg)

### 任务管理

任务列表显示状态和进度，详情页查看每个节点的状态及操作记录。

![任务列表](docs/images/tasks.jpg)

<details>
<summary>查看任务详情</summary>

![任务详情](docs/images/workflow.jpg)

</details>

<details>
<summary>查看数据看板</summary>

![数据看板](docs/images/dashboard.jpg)

</details>

## 部署

前后端使用根目录 Dockerfile 和 Compose 一起构建。执行：

```bash
mkdir -p data/.platform output
bash scripts/start.sh
```

浏览器访问 `http://服务器IP:8002/`，无需登录。更新源码后再次执行同一命令。平台没有登录鉴权，请只在受控网络访问，或在前面增加反向代理限制访问。配置、测试和迁移方法见 [部署文档](docs/deployment.md)。

```text
labelvla/
├── frontend/             # Studio 前端源码，dist 为构建产物
├── backend/
│   ├── bridge.py         # 统一 Web 服务入口
│   ├── bridge_ext/       # 任务、保存和版本接口
│   └── labelme/          # LabelVLA 数据与标注引擎
├── tests/backend/        # 独立数据与任务流程测试
├── data/                 # 原始数据与平台数据库
├── output/               # 数据集名/数据集名vN
├── Dockerfile            # 完整前后端镜像
├── compose.yaml          # 挂载、端口与运行配置
└── scripts/              # 构建、启动、检查与测试入口
```

标注保存在 output 版本的 `segments/` 中，平台数据库位于 `data/.platform/platform.db`。data、output、node_modules 和前端构建产物均不提交 Git。

## 其他文档

- [使用指南（截图 + 录屏，含旧版登录界面，仅作流程参考）](tutorial/site/index.html)
- [平台设计](docs/platform-design.md)
- [数据集版本](docs/dataset-versions.md)
- [SAM 接口约定](docs/sam3-api-requirements.md)

使用及分发时请保留上游组件的许可证和版权声明。
