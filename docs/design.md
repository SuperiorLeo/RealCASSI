# RealCASSI 项目主页 — 设计文档

- 日期：2026-12-01
- 站点根目录：`.../aaai2027/Final/realcassi-web/`（与参考站 `any2bokeh/` 同级）
- 论文源：`.../Final/arxiv/AAAI2027_RealCASSI_arxiv/{main.tex, Fig/*.pdf}`

## 1. 意图与为什么

为刚中稿的 AAAI 2027 论文 **RealCASSI** 做一篇学术项目主页。形态**沿用参考站 `any2bokeh/`（ProPainter/Bulma 模板）的版式与视觉语言**：hero 标题区 → 主图 → TL;DR → 大图/对比 → Abstract → Method → 结果 → BibTeX → Footer。

差别：参考站是视频论文、以 "twentytwenty 前后拖动滑块" 当主角；我们是图像论文、无视频，且对比图是 "Ours + 8 个 baseline" 的多栏拼图。因此**结果区以完整大图为主，只在能干净对齐的两张图之间加滑块**（用户已选方案 C）。

目标受众：审稿人 / 同行研究者。目标是让人 30 秒内看懂"我们解决了 Simu-to-Real gap，且实测最好"，并能顺手读三项创新。

## 2. 目标 / 非目标 / 反目标

**目标**
- 一屏内传达论文卖点；三项创新各有清晰配图与短文案。
- 真实场景波长对比、benchmark 结果、附录亮点图都能在页面内被"适当引用"到，而不是只看主图。
- 断网双击 `index.html` 即可完整预览（字体/JS/公式全部本地化，无外链依赖）。

**非目标（本轮不做）**
- 不上线部署、不加统计/埋点、不做暗色模式、不做中英切换。
- 不做视频（论文无视频素材）。
- 不自建后端 / 不接 HuggingFace Demo。

**反目标（做了就算失败）**
- 数字/结论与论文不一致（必须逐字对齐 Table 1、NR-IQA 表）。
- 为了做滑块而把拼图裁歪、裁丢信息，或把 baseline 截断造成误导。
- 需要联网才能看，或 MathJax/字体在 `file://` 下失效导致排版崩。

## 3. 约束

- **离线本地预览优先**：所有 CSS/JS/字体/公式本地化；`file://` 双击可用。
- **内容全部来自论文**（tex / Fig），英文正文（与论文、学术项目页一致）。
- 图片源均为 PDF，需转高分辨率 PNG；结果类 PDF 页面留白很大，**必须按内容 bbox 紧裁**再栅格化。
- 站点根目录新建，**不改动** `arxiv/` 与 `any2bokeh/`。

## 4. 方案取舍（已定）

| 方案 | 结果区做法 | 取舍 | 结论 |
|---|---|---|---|
| A | 照搬 twentytwenty 滑块，只放图 | 需手工裁单栏并对齐，易裁歪，丢失"多 baseline 同框"说服力 | 否 |
| B | 纯图集/轮播，无交互 | 信息最全最稳，但少了参考页的交互感 | 否 |
| C | **完整大图为主 + 关键处加滑块** | 保留交互爽点，又不硬裁拼图 | **采用** |

## 5. 页面结构（自上而下）

1. **Hero**：标题、作者、单位、链接按钮（arXiv / Code / Paper-PDF）。
   - 标题：*RealCASSI: Towards Real-world Spectral Snapshot Compressive Imaging with One-Step Diffusion Model*
   - 作者：Yihong Leng¹²*, Siming Zheng²*, Jinwei Chen², Bo Li², Jiaojiao Li¹†, Peng-Tao Jiang²†（* 共一，† 通讯）
   - 单位：¹ Xidian University，² vivo Mobile Communication Co., Ltd.
   - 链接：arXiv（待填 URL）、Code（待填 URL；无则置灰/隐藏）、Paper（本地 `AAAI2027_RealCASSI_arxiv.pdf` 复制到站内 `assets/pdf/`）
2. **TL;DR** 高亮条：一句话概括（"We **narrow** the Simu-to-Real gap in CASSI with a physics-consistent degradation pipeline + one-step diffusion unfolding"）。
   - 措辞口径：与论文摘要一致用 **narrow**（不写 close）；"best on real data" 仅用于视觉质量与 RealCASSI-Benchmark 的结论，**不声称 NR-IQA 每项都最好**（MUSIQ/CLIPIQA 并非第一），并在页面完整展示 NR-IQA 表让数据自证。
3. **主图（首图）**：`Teaser3`（全宽）。图注：真实场景各方法 sRGB 对比 + 光谱仪参考曲线，Ours 最接近参考光谱。
4. **Abstract**：论文摘要原文。
5. **Method / Three Key Ideas**（三段式，每段图标编号 + 大图 + 2–4 句）：
   - **① Real-world degradation pipeline（新 vs 旧建模）** — 图 `pipeline3`。
     讲清：旧 = 只在理想压缩上叠 shot noise 再 fine-tune；新 = PSF 模糊 + mask 缺陷（边缘软化/非均匀透过率）+ 色散几何错位 ε + shot/system 噪声 + 量化，物理一致 → 缩小 Simu-to-Real gap。配 **Eq.(2)** 的退化式（静态公式图）。
   - **② Generative unfolding（重建过程展开）** — 图 `RealCASSI5` 面板 (a) + (b)。
     讲清：把重建展开为多阶段，交替"可学习投影 ↔ 混合先验 prox"；早期靠 measurement prior 恢复粗结构、中期引入 diffusion 结构先验、后段 PGSF 融合；coarse-to-fine + UPO（DPO 式，用中间输出当负例、GT 为正例、末级当锚点）逐步强化。配 **Eq.(5)** 交替优化式（静态公式图）。UPO 仅用文字 + Eq.(5) 说明，**不单独配图**（本轮不做 Ablation）。
   - **③ Network & modules（网络总览）** — 图 `RealCASSI5` 面板 (c) + 物理结构先验（HSI2RGB→VAE→1-step SD→sRGB2HSI）。
     讲清：PGSF 用物理编码 mask 当"编码强度图"，做 spatial/spectral calibration 再 fusion，平衡 measurement 保真与 SD 结构细节；one-step SD 提供强结构先验，无多步采样开销。
6. **Real-world vs Simulated Results（结果）**：
   - `simu_aaai`（benchmark：sRGB + 3 波长）、`real_aaai`（真实场景：sRGB + 3 波长）。
   - **滑块×2（真实场景）**：
     - 滑块 A：`real_aaai` 单场景（doll）sRGB，**PSRSCI(ICLR'25) ↔ Ours**。
     - 滑块 B：`Sup_vis_eccv_toy_1` 里同一真实场景的单波长，**DAUHST ↔ Ours**（toy 图每个是一场景 × 各方法列）。
     - 标签只写方法名与年份，**不写"最强基线"**（PSRSCI 仅 baseline 平均 PSNR 最高，SSIM/SAM 并非最好）。
   - **单波长细化对比**：附录 `Sup_vis_eccv_smu_l_1..4`（benchmark）与 `Sup_vis_eccv_toy_1..4`（真实）放入"More wavelength-wise results"网格/折叠区（滑块 B 用过的 toy 图可同时在此复用）。
7. **Benchmark（RealCASSI-Benchmark）**：
   - `Sup_bench_now`（`Sup_vis_bench_now2`：旧 benchmark 的测量长什么样，说明"只有压缩退化"）。
   - `Sup_rgb_bench_com`（GT：旧 256 crop vs 我们 512 crop，同场景更清晰）。
   - `Sup_vis_realcassi_ben2`（3 行：GT / 旧 pipeline 测量 / 旧 real-deg 模拟 / 我们的测量）。
   - **滑块×3**：旧 compression-only 测量 ↔ 我们 RealCASSI-Benchmark 测量（从 `Sup_vis_realcassi_ben2` 的第 2 行与第 4 行按等宽 tile 裁同场景）。
   - **结果表**：Table 1 的 **Average 列**（PSNR/SSIM/SAM，9 方法 + Ours）做成 HTML 表；并在表下注明"完整 10 场景逐列结果见论文 PDF"。
8. **NR-IQA 指标表**（真实数据）：LIQE/MUSIQ/MANQA 等，HTML 小表。
9. **BibTeX** + **Footer**（沿用参考站结构；右下角注明"template adapted from ProPainter/Any-to-Bokeh"）。

> 用户已定：**本轮不做 Ablation 小节**（后续想要再加）。因此 UPO 只在创新②用文字 + Eq.(5) 说明，不单独配图。

### 视觉草图（结果区，方案 C）

```
[ 大图 real_aaai：sRGB + 3 波长 × 10 方法（全宽） ]
[ 滑块×2 ]  PSRSCI |← 拖动 →| Ours   (sRGB 单栏)
--------------------------------------------------
Benchmark
[ 大图 Sup_rgb_bench_com（GT 清晰度对比）]
[ 滑块×3 ]  旧测量 |← 拖动 →| 我们测量（同场景 tile）
[ HTML 结果表：Average PSNR/SSIM/SAM ]
```

## 6. 素材映射（PDF → PNG → 区块）

> 统一流程：读 PDF 内容 bbox → 紧裁 → 300 DPI 栅格化 → PNG（对超大图可 240 DPI）。全部写入 `assets/images/`。面板裁剪坐标写死在脚本里，生成后**逐张目检**（尺寸 + 视觉）再进页面。

| 输出 PNG | 源 PDF | 处理 | 用于 |
|---|---|---|---|
| `teaser.png` | Teaser3 | 全图紧裁 | 首图 |
| `pipeline.png` | pipeline3 | 全图紧裁 | 创新① |
| `net_overview.png` | RealCASSI5 | 裁面板 (a) | 创新②③ |
| `net_projection.png` | RealCASSI5 | 裁面板 (b) | 创新② |
| `net_pgsf.png` | RealCASSI5 | 裁面板 (c) | 创新③ |
| `net_prior.png` | RealCASSI5 | 裁"Physics Structural Prior"横条 | 创新③ |
| `res_simu.png` | simu_aaai | 全图紧裁 | 结果 |
| `res_real.png` | real_aaai | 全图紧裁 | 结果 |
| `bench_gt.png` | Sup_rgb_bench_com | 全图紧裁 | Benchmark |
| `bench_cmp.png` | Sup_vis_realcassi_ben2 | 全图紧裁 | Benchmark |
| `bench_now.png` | Sup_vis_bench_now2 | 全图紧裁 | Benchmark |
| `wl_simu_1..4.png` | Sup_vis_eccv_smu_l_1..4 | 全图紧裁（A4 页，按内容 bbox） | 单波长对比 |
| `toy_1..4.png` | Sup_vis_eccv_toy_1..4 | 全图紧裁 | 单波长对比（滑块 B 复用） |
| `slide_bench_existing_s{k}.png` / `slide_bench_ours_s{k}.png` | Sup_vis_realcassi_ben2 | 第2/第4行按 10 等分列裁同场景 | 滑块 |
| `slide_real_psrsci.png` / `slide_real_ours.png` | real_aaai | 首行 sRGB 按 10 等分列裁（PSRSCI 列 vs Ours 列） | 滑块 A |
| `slide_toy_dauhst.png` / `slide_toy_ours.png` | Sup_vis_eccv_toy_1 | 选一波长，按方法列裁（DAUHST vs Ours） | 滑块 B |

- 场景下标 k 取能看出差异的 2–3 个（如 mug、pattern、crayons），脚本生成后目检定下标。
- 等分列裁剪：先按内容 bbox 紧裁版计算每列宽，避免把留白算进去。

## 7. 交互（twentytwenty）实现

- 复用参考站 `assets/js/jquery.event.move.js` + `jquery.twentytwenty.js` + `twentytwenty.css`。
- 每对滑块两张图必须**同像素尺寸**（由同一等分列裁剪保证）。
- 2 个真实场景滑块 + 3 个 benchmark 测量滑块；其余全是静态大图/网格，不做无意义的拖动。

## 8. 技术实现

- **模板/样式**：复制参考站 `bulma.min.css`、`bulma-carousel.min.css`、`bulma-slider.min.css`、`fontawesome.all.min.css` + `webfonts/`、`index.css`、`style.css`、`twentytwenty.css` 到本地 `assets/`。
- **JS 本地化**：复制 bulma-carousel/slider、twentytwenty、event.move；**jQuery 下载到本地**（参考站走 CDN，断网会挂）。
- **字体**：不引 Google Fonts；用系统字体栈近似（`"Google Sans","Noto Sans",-apple-system,"Segoe UI",Roboto,Arial,sans-serif`），确保离线一致。
- **公式**：不引入 MathJax 运行时（离线字体依赖重）。**Eq.(4) 退化式、Eq.(5) 交替优化式**用项目 LaTeX 编译成 PNG（`tectonic` 已装），紧裁后作静态 `<img>`；失败则退回 HTML/CSS 排版。
- **表格**：结果表、NR-IQA 表用 HTML（可横向滚动），数字逐字校对论文。
- **构建脚本** `scripts/build_assets.py`（PyMuPDF + PIL）：
  1. 按第 6 节映射导出所有 PNG（含面板/等分列裁剪）；
  2. 打印 manifest（文件、尺寸、是否近全白/空白），供目检；
  3. 可重复运行，幂等覆盖。
- **目录**
  ```
  realcassi-web/
    index.html
    docs/design.md
    scripts/build_assets.py
    assets/css/...  assets/js/...  assets/webfonts/...
    assets/images/*.png     assets/pdf/AAAI2027_RealCASSI_arxiv.pdf
  ```

## 9. 验证（完成判定）

- `file://` 直接打开 `index.html`（断网）无报错、无外链请求失败导致的样式崩坏；滑块可拖、carousel 可切换。
- 所有图片无大块白边、无裁歪；滑块两张图对齐。
- 数字、作者、单位、摘要与论文一致。
- Chrome headless 截图整页，逐屏目检（可复用本机 Chrome for Testing + puppeteer 的既有做法）。

## 10. 留给用户确认 / 后续

- **链接**：arXiv URL、Code 仓库 URL —— **用户已定：先留空**（不渲染或置灰占位，不填假链接）。
- **Ablation 小节**：用户已定本轮不做。
- 文案（TL;DR、各创新段落）先由我按论文起草，你可改。
- 本轮只做本地预览；部署（GitHub Pages 等）另开任务。

## 11. 留给构建者的自由

- 具体排版间距、图片最大宽度、carousel 每屏张数、移动端断点。
- 复印件的措辞润色（不改事实）。
- 滑块最终选哪 2–3 个场景（以"差异肉眼可辨且裁剪对齐"为准）。
## Revision 2026-12-02 (v2)

- Method ①: show the conventional (ideal) CASSI model **and** our pipeline equation, with new degradation terms in blue (image `eq_pipelines.png`).
- Merge innovations ② and ③ into one section using the **full** `RealCASSI5` figure (no panel splitting, `net_full.png`), keeping Eq. (5).
- Results: five left/right sliders on the five Teaser3 real-world scenes; each scene pairs Ours against a different baseline (TSA-Net, CST, DAUHST, PADUT, PSRSCI). `res_simu`/`res_real` and the wavelength gallery were removed from the page.
- Benchmark: the measurement comparison big figure (`bench_cmp.png`) now precedes ten per-scene sliders (Conventional ↔ Ours) laid out in two columns, followed by the average results table and NR-IQA.
- Sliders derive their aspect ratio at load time from the last image, then initialize.
## Revision 2026-12-02 (v3): native result files instead of PDF crops

- The five real-world sliders no longer slice `Teaser3.pdf`; `scripts/build_real_assets.py`
  now reads the raw 660×660 renderings (`Final/CVPR_Results/Real_World_RGB/*/k.png`,
  `Final/Real/PSRSCI/sceneK.png`), applies one shared 600 px centred crop per scene,
  writes 560 px WebP tiles (`real_s{K}_{method}.webp`, ~20–35 KB each). Rationale:
  the PDF crops were resampled and slightly soft; the native files are the actual data.
- Baseline per scene is now TSA-Net, SSR, DAUHST, PADUT, PSRSCI. CST was dropped:
  `Final/Real/CST-L/CST-L/cst_pred_scene0*.png` is a different, spatially corrupt
  export (scene 3 upside down) that does not match the paper's CST column, so it must
  not be presented as CST. The paper figure `teaser.png` still shows the full ten-method
  comparison including CST.
- Figures that only exist as PDFs (teaser, pipeline, network, equations, benchmark)
  stay rasterised, but `scripts/slim_assets.py` caps them at 2200 px wide
  (20.7 MB → 7.9 MB) and the paper PDF was losslessly recompressed (37 MB → 19 MB).
- Unused figures (`teaser_s*`, `slide_*`, `res_*`, `toy_*`, `wl_simu_*`, `net_*` panels,
  `bench_gt/bench_now`, `_debug_*`) moved out of `assets/images` (kept in `.cache/`,
  which is git-ignored).
- `scripts/check_page.mjs` replaces the macOS-only puppeteer path: it drives Chrome over
  the DevTools protocol, asserts 15 initialised sliders, no broken images, no console
  error and no mobile overflow, and writes `.cache/shots/{desktop,mobile}.png`.
- Deployment scaffolding added: `.nojekyll`, `.gitignore`, `README.md` with the GitHub
  Pages steps.
## Revision 2026-12-02 (v4): paper's own Table 1, sliders regrouped

- The results table is no longer re-typed in HTML. `scripts/build_table_figure.py`
  renders Table 1 (10 scenes + Average, with the red/pink and blue/cyan
  best/second-best highlights) from the paper PDF at 450 dpi into `table1.png`
  (3167×1595). The caption now carries the paper's own table caption. Clicking the
  table opens the full-size image; on narrow screens it pans inside `.table-scroll`
  (min-width 720 px) instead of shrinking to an unreadable width. The HTML table with
  just the averages was removed — the image is the paper's original.
- The ten benchmark measurement sliders moved from the Benchmark section to directly
  below the real-world sliders, under a new `Measurement comparisons` heading, so both
  interactive blocks are visible before the teaser figure. The Benchmark section now
  keeps the measurement figure (`bench_cmp.png`), Table 1 and the NR-IQA table.
- `check_page.mjs` gained `SHOT_SELECTOR=<css selector>` to crop a single element from
  the emulated viewport (used to verify the mobile table panning).
- NR-IQA numbers were re-checked against Table 3 of the paper; the HTML table matches
  digit for digit and stays as HTML because it is short and fits any screen.
## Revision 2026-12-02 (v5): new paper title

- Title changed everywhere it is displayed to
  *RealCASSI: Bridging the Simulation-to-Real Gap in Spectral Snapshot Compressive
  Imaging with Physics-Guided One-Step Diffusion* — the `<title>`, the hero `<h1>`, the
  BibTeX entry and the README. `docs/` keeps the earlier wording as history.
- ⚠ The paper PDF in `assets/pdf/` still carries the previous title: it was compiled
  from `AAAI2027_RealCASSI_arxiv/main.tex` line 210, which was left untouched. Recompile
  from the updated `main.tex` and drop the new PDF in before arXiv submission, or ask
  for the PDF to be rebuilt locally.
## Revision 2026-12-02 (v6): reference RGB row

- The Real-world comparisons section now opens with a **Reference RGB** strip: the five
  camera sRGB frames (`Final/Real/ref_RGB/{k}.png`, byte-identical to
  `Real_World_RGB/real_rgb/scene{k}.png`) laid out on the same five-column grid as the
  sliders below, so each column pairs reference → baseline ↔ Ours. They are kept
  full-frame rather than cropped like the reconstructions: the camera sees a slightly
  wider field, and cropping to 600/660 would zoom it past the reconstruction.
- `build_real_assets.py` emits `ref_s{K}.webp` (360 px, ~10–30 KB) next to the tiles.
## Revision 2026-12-02 (v7): captions and footer wording

- The real-world intro now states the shared rendering protocol: *"All reconstructed
  HSIs are reprojected into sRGB using a unified process."* The build detail ("tiles are
  cropped from the native reconstructions, not from the paper PDF") was internal
  bookkeeping and is gone from the page.
- The Reference RGB note no longer implies registration: it says these are RGB
  photographs of the same scenes, **not spatially aligned** with the reconstructions,
  usable only as a colour/content reference.
- Footer replaces the template credit with our own line ("Built with Bulma and the
  twentytwenty slider. Layout and text by the RealCASSI authors."), matching what the
  page actually uses. Earlier notes in this document still describe the original
  any2bokeh-derived plan; they are kept as history.
## Revision 2026-12-02 (v8): captions sit on top of the block they describe

- Each caption now belongs to the row under it: `Reference — RGB photographs of the
  same five scenes, not spatially aligned with the reconstructions.` sits directly
  above the reference row, and the `Drag each slider …` sentence (including *All
  reconstructed HSIs are reprojected into sRGB using a unified process.*) sits directly
  above the slider row. Previously both sat above the reference row, which read as if
  they described the reference images.
- The reference tiles gained `Scene 1–5` labels so the column mapping to the slider
  labels is explicit.
## Revision 2026-12-02 (v9): caption style, section names, method framing, NR-IQA figure

- **One caption convention everywhere**: a bold label, a colon, then regular text.
  Em dashes and trailing periods after the label are gone; body text is no longer bold
  (the only exception was removed: `narrows` in the TL;DR). Applies to the TL;DR,
  Reference, Reconstructions, Measurements, all figure captions, Table 1, and the two
  `Our solution` run-ins in Method.
- Section names: *Real-world comparisons* → **Real-world Reconstruction Performance
  Comparisons**; *Measurement comparisons* → **Synthetic Real-world CASSI Pipeline
  Comparisons** (the tiles show compression-only vs our synthetic pipeline).
- Method now mirrors the Introduction: a lead sentence, then *Challenge 1: incomplete
  coverage of real-system degradations* and *Challenge 2: weak priors for real-world
  scenes*, each followed by a bold `Our solution:` paragraph and its figure. Content is
  the paper's own argument, condensed for the page.
- NR-IQA section gained `res_real.png` (paper Fig. `real_aaai.pdf`): sRGB plus the
  466.0/594.5/648.0 nm bands for all ten methods. Rendered at 300 dpi then capped to
  2200 px by `slim_assets.py` (3.3 MB → 1.2 MB).
- Fixed the BibTeX block: Bulma's `.content pre` clipped the long title line, so the
  page now wraps it (`white-space: pre-wrap; overflow-x: visible`).
## Revision 2026-12-02 (v10): navigation, wavelength viewer, spacing pass

- **Sticky top navigation** (`nav.sitenav`): RealCASSI · Comparisons · Method ·
  Benchmark · NR-IQA · Wavelengths · BibTeX. `position: sticky`, horizontally
  scrollable on narrow screens, and an IntersectionObserver highlights the section in
  view; `scroll-margin-top` keeps headings clear of the bar.
- **Wavelength viewer** section before BibTeX: tabs *Simulated (RealCASSI-Benchmark)* /
  *Real-world scenes*, a Scene 1–4 switch, and one large figure at a time
  (`wl_simu_{1..4}.webp`, `wl_real_{1..4}.webp`, 1500 px, ~240–350 KB each, rendered by
  `build_appendix_assets.py`). One image loads instead of eight, and clicking opens it
  full size. `check_page.mjs` now clicks through the tabs and asserts the image and
  caption change.
- **Spacing pass**: removed the ad-hoc `padding-top` on the teaser section so section
  rhythm is uniform; reduced the `.hr` margin to 34 px; added breathing room between
  the benchmark paragraph and its figure; the mobile H1 drops to 1.5 rem (was 2.5 rem,
  which wrapped to ten lines at 390 px); the footer's 16 px icon became a text link.
- Affiliation line now reads *vivo BlueImage Lab, vivo Mobile Communication Co., Ltd.,
  China*.
## Revision 2026-12-02 (v11): TL;DR removed, vertical rhythm tightened

- The yellow **TL;DR** callout is gone; the hero now goes straight from the link
  buttons to the comparisons.
- Spacing is measured, not eyeballed: `scripts/gap_report.py` scans a full-page
  screenshot for runs of near-white rows. Before this pass
  the section boundaries were 125–134 px; the page is now driven by
  `section.section { padding: 1.2rem 0 }`, `figure.fig { margin: 1rem auto }`, a 2.2 rem
  gap before the measurement grid, and a slimmer footer, bringing every boundary to
  ~55–73 px and the page from 9733 px to 9144 px.
- The `.hero-body` padding dropped to `2rem 1.5rem 1.4rem` so the title does not float
  below the navigation bar.
## Revision 2026-12-02 (v12): row captions belong to their grid

- The three row captions (*Reference*, *Reconstructions*, *Measurements*) were living
  inside the centred `.column` that also holds the heading, so they were 763 px wide
  above a 960 px grid, and the `.columns` padding/margin pushed the first row 40 px
  down. They are now bare siblings of the grid with a `.row-caption` class:
  `max-width: none; margin: 0 0 .55rem`, i.e. exactly the grid width and a 9 px gap.
- `.slide-block` lost its `margin: .4rem auto 1.2rem`; the grid `gap` alone spaces the
  cells (saves ~14 px per row and removes the trailing margin under every grid).
- Navigation gained **Abstract** (`#abstract`), between Comparisons and Method.
- Page height 9144 → 8949 px; measured with `MEASURE_SELECTOR` in `check_page.mjs`,
  which prints element boxes and the gaps between them.
## Revision 2026-12-02 (v13): one description for the wavelength viewer

- The section text no longer mixes the explanation with state-dependent wording. The
  paragraph is now the single description of the whole block — *every method, including
  the sRGB row, at seven wavelengths 453.5–481.5 nm, one scene per figure; pick a set
  and a scene below* — and does not change when the user switches.
- Only the figure caption follows the selection, and it now states the source alone:
  `**Source**: RealCASSI-Benchmark, scene 1.` / `**Source**: real-world scene 3.`
  (previously it repeated the wavelength range, duplicating the paragraph above).
## Revision 2026-12-05 (v14): arXiv is the canonical paper, Code is live

- The **Paper** button and the footer's *Paper (PDF)* link are gone, and
  `assets/pdf/AAAI2027_RealCASSI_arxiv.pdf` (19 MB) is deleted from the repository.
  arXiv will be the single canonical copy, so there is no second PDF to keep in sync —
  which also brings the published site from ~30 MB to ~10 MB.
- The hero now has two links: a disabled **arXiv (soon)** placeholder and a live
  **Code** button pointing at <https://github.com/vivoCameraResearch/RealCASSI>.
  The footer's PDF icon/link became *Code on GitHub*.
- When the arXiv identifier exists, swap the placeholder span for an anchor; nothing
  else on the page references a local PDF any more (the v5 note about the PDF title no
  longer applies).
