# 鹈鹕骑自行车 · 三模型同屏对比与过程重演交付说明

## 1. 目录结构与产出清单

项目目录：`C:\Users\86138\orca\projects\Home\astro-motion-duel\`

- **GitHub Pages 静态发布目录（可直接部署）**：`site/`
  - `site/index.html`：三模型等权同屏对比主页面（桌面三栏、手机自适应、统一播放/暂停/重播、单独放大、全屏、Gemini 日间/日落与车铃快捷控制、内置「过程重演」切换播放）。
  - `site/replay.html`：1080×1920 竖屏三模型「多光标过程重演」实时引擎（基于三份真实 SVG 路径实时计算 `getPointAtLength`，5 枚不同颜色描边光标沿轮圈/车架/传动/鹈鹕/海岸真实笔迹分工绘制，19s–28s 三版同步试骑；明确标注「过程重演」，无配乐、无社交平台 UI）。
  - `site/works/gpt.html`：GPT-6.3-Astra · Ultra 桌面原版作品（`鹈鹕骑行记 · 海风一路相随`，离线封装 + `postMessage` 同步控制桥接）。
  - `site/works/codex.html`：Codex Orca 协作版（`海风快递 · 鹈鹕骑自行车`，可在 GPT 卡片底部切换查看）。
  - `site/works/gemini.html`：Gemini 4 Neon · Extra High 离线净化版（移除远端 `tailwindcss.min.js`，完整保留原版 SVG、双骨 IK、鱼篮、车铃及日间/日落模式）。
  - `site/works/deepseek.html`：DeepSeek 版本离线副本（只读复制自 `pelican-deepseek/index.html`，未改动原目录，保留完整 `window.PelicanRide` 逻辑）。
  - `site/.nojekyll`：避免 GitHub Pages 触发 Jekyll 过滤。
- **GitHub Actions 最小权限部署模板**：`deploy/pages.yml`（推送至仓库 `.github/workflows/pages.yml` 即可自动部署 `site/`）。
- **本地渲染与回归验证脚本**：
  - `tools/render_replay_video.py`：使用 Playwright + `imageio_ffmpeg` 逐帧渲染 1080×1920 30fps 无配乐 H.264 MP4 到 `media/pelican-process-replay-3models.mp4` 和 `site/media/pelican-process-replay-3models.mp4`，并导出 6 张关键帧截图至 `previews/video-keyframes/`。
  - `tools/verify_site.py`：在本地模拟 GitHub Pages 子路径 `/pelican-duel/`，实测桌面（1440×960）与手机（390×844）交互、零外部请求和零报错，保存截图到 `previews/site-verify-*.png`。
- **原件保留**：
  - `codex.html`、`originals/gemini.html`、`C:\Users\86138\orca\projects\Home\pelican-deepseek\index.html` 及桌面原文件均保持未修改。

## 2. 一键渲染 MP4 与本地验证命令

```powershell
cd C:\Users\86138\orca\projects\Home\astro-motion-duel

# 1) 渲染 1080x1920 30fps 多光标过程重演 MP4（如已确认 DeepSeek 型号，可加 --ds-name / --ds-tier）
python tools\render_replay_video.py

# 2) 本地模拟 GitHub Pages 子路径实测桌面端与移动端
python tools\verify_site.py
```

## 3. 已确认的三模型署名

- **GPT-6.3-Astra · Ultra**
- **Gemini 4 Neon · Extra High**
- **DeepSeek-V4.1-Flash (1214) · High**

如需调整，直接修改 `site/index.html` 的 `MODEL_CONFIG` 与 `site/replay.html` 的对应标签（或渲染 MP4 时传入 `--ds-name` / `--ds-tier`）。

## 4. 推送与开启 GitHub Pages

确认目标仓库地址并完成 `gh auth login` 后，将 `site/` 与 `deploy/pages.yml`（放到 `.github/workflows/pages.yml`）推入仓库 `main` 分支，并在仓库 Settings → Pages 选择 Source 为 **GitHub Actions** 即可发布。
