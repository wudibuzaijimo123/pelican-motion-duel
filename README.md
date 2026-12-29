# Pelican Motion Duel · 鹈鹕骑自行车三模型 2D SVG 动画同屏对比

同一提示词下，三款大模型独立生成的纯 HTML/SVG 2D 动画同屏对比与「多光标过程重演」静态展示站。

> **在线预览（GitHub Pages）**：<https://wudibuzaijimo123.github.io/pelican-motion-duel/>

## 原始测试提示词（三模型相同）

> 鹈鹕骑自行车测试，这个应该没问题  
> 提示词：创建一个HTML，内容是SVG，绘制一个鹈鹕骑自行车的2D动画。

## 参展模型与档位

| 栏位 | 模型名称 | 推理档位 | 作品特征 | 独立入口 |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **GPT-6.3-Astra** | **Ultra** | 红白骑行帽 + 飘动红围巾 + 复古红车，阳光海岸与灯塔帆船（支持卡片底部切换查看协作版翡翠绿单车） | `site/works/gpt.html` |
| 2 | **Gemini 4 Neon** | **Extra High** | 复古珊瑚红单车 + 藤编鱼篮 + 黄铜车铃，双骨 IK 脚蹼锁踏板，支持「日间 / 日落模式」与车铃音效 | `site/works/gemini.html` |
| 3 | **DeepSeek-V4.1-Flash (1214)** | **High** | 黄昏海岸海报风《Pelican Express》，8 秒 240 帧无缝循环，含跃鱼涟漪与逐帧时间轴接口 | `site/works/deepseek.html` |

## 站点功能

- **三版等权同屏对比**：桌面端三栏等权、移动端自适应，三个作品通过独立 `<iframe>` 隔离运行，互不干扰。
- **全局同步控制**：顶部支持统一播放/暂停（`Space`）、统一重播（`R`），单卡支持放大查看原版完整控件、全屏以及 Gemini 日落/车铃快捷操作。
- **多光标「过程重演」竖屏短片（1080×1920）**：
  - 明确标注「过程重演」（基于三份真实 SVG 矢量路径实时计算笔迹与光标贴合，不冒充实时录屏，无配乐、无社交平台 UI）。
  - 5 枚不同颜色描边光标沿轮圈、车架、传动、鹈鹕与海岸路径分工绘制并逐层上色，结尾三版同步完整试骑。
  - 页面同时提供实时交互式过程重演（`site/replay.html`）与导出的 H.264 MP4 成片播放。
- **纯离线与子路径兼容**：全站使用相对路径、零外部 CDN 脚本，可直接部署至 GitHub Pages 根路径或仓库子路径。

## 目录结构

```text
.
├── .github/workflows/pages.yml   # GitHub Actions 最小权限 Pages 部署工作流
├── site/                         # GitHub Pages 静态发布目录
│   ├── index.html                # 三模型同屏对比主页
│   ├── replay.html               # 1080x1920 三模型多光标过程重演引擎
│   ├── .nojekyll
│   ├── media/                    # 渲染后的 H.264 MP4 成片
│   └── works/                    # 三份离线隔离原作品（gpt / gemini / deepseek / codex）
├── tools/
│   ├── render_replay_video.py    # Playwright + FFmpeg 导出 1080x1920 30fps MP4 与关键帧
│   └── verify_site.py            # 模拟仓库子路径的桌面/移动端无头验证脚本
└── DELIVERY.md                   # 本地渲染与校验说明
```

## 本地预览与视频渲染

需要 Python 3.12+、Playwright（Chromium）及 `imageio-ffmpeg`：

```bash
# 1. 导出 1080x1920 30fps 多光标过程重演 MP4 及关键帧
python tools/render_replay_video.py --ds-name "DeepSeek-V4.1-Flash (1214)" --ds-tier "High"

# 2. 模拟仓库子路径校验桌面端与移动端无头渲染（零外链、零报错）
python tools/verify_site.py

# 3. 本地 HTTP 预览站点
python -m http.server 8080 --directory site
```

## GitHub Pages 部署

仓库已内置最小权限工作流 `.github/workflows/pages.yml`（`contents: read`、`pages: write`、`id-token: write`）。推送到 `main` 分支并在仓库 **Settings → Pages** 中将 Source 设为 **GitHub Actions** 后即可自动构建上线。
