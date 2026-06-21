# Trace Viewer — 离线 Trace 可视化工具包

两个互补方案，均**完全离线**，适用于内网交付。

## 📂 文件说明

```
tarce/
├── trace_viewer.html          # 方案A: 轻量级独立查看器（双击即用）
├── embed_trace.py             # 将 JSON trace 嵌入 trace_viewer.html 生成自包含 HTML
├── perfetto-ui/               # 方案B: 完整 Perfetto UI 离线包
│   ├── index.html             #   Perfetto UI 入口
│   ├── start.py               #   Python HTTP 服务器（处理 WASM MIME 类型）
│   ├── start.sh / start.bat   #   一键启动脚本
│   └── v56.1-c794fceab/       #   版本化资源（JS/WASM/CSS/字体）
├── softmax_o3pipe.json        # 示例 trace（gem5 O3 pipeline, 45MB）
└── download_ui.py             # 工具: 从 ui.perfetto.dev 拉取/更新 Perfetto UI 资源
```

## 🚀 快速开始

### 方案A — trace_viewer.html (轻量，推荐快速浏览)

直接双击打开 `trace_viewer.html`，拖拽 JSON trace 文件到页面即可。

支持 Chrome Trace Event 格式（`traceEvents` 数组），含 gem5 / Perfetto / chrome://tracing 导出的 trace。

#### 生成自包含 HTML

```bash
python3 embed_trace.py trace_viewer.html my_trace.json
# → my_trace.html (可离线直接打开，无需选文件)
```

### 方案B — Perfetto UI (完整分析功能)

```bash
cd perfetto-ui
./start.sh           # macOS/Linux
# start.bat          # Windows
```

浏览器打开 `http://127.0.0.1:8080/`，拖拽 JSON trace 文件即可。

> **注意**: Perfetto UI 必须通过 HTTP 服务器访问（WASM 安全策略要求），不能直接双击打开。

## 📦 内网部署

整个 `tarce/` 目录拷贝到内网机器：

```bash
# 方案B (Perfetto UI)
cd perfetto-ui
python3 start.py 8080    # 自定义端口
```

客户浏览器访问 `http://内网IP:8080/`。**不依赖任何外部网络。**

## 🔧 更新 Perfetto UI 版本

```bash
python3 download_ui.py
```

## 格式支持

| 格式 | trace_viewer.html | Perfetto UI |
|------|:---:|:---:|
| Chrome Trace JSON (`traceEvents`) | ✅ | ✅ |
| Perfetto Proto | ❌ | ✅ |
| Systrace HTML | ❌ | ✅ |
| Android logcat | ❌ | ✅ |
| FTrace | ❌ | ✅ |
