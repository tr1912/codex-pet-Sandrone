# Jumping 傲娇跺脚动画修复 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将“茶会桑多涅”v2 桌宠第 4 行 `jumping` 的 5 帧坐姿弹跳替换为双手抱胸的傲娇单次跺脚动画，并保持其他图集行不变。

**Architecture:** Image Gen 只负责生成一条完整的 5 帧动作条；`hatch-pet` 脚本负责透明帧提取、检查、去色键、预览和最终校验。一个小型确定性替换工具只把已生成、已提取的 5 个帧写入现有 v2 图集第 4 行，并用像素比较证明其他行未变化。

**Tech Stack:** Image Gen、Python 3、Pillow、`hatch-pet` v2 脚本、WebP/PNG、JSON QA 报告。

## Global Constraints

- 角色生成只使用 `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/references/reference-01.jpg` 这一张角色参考图。
- 5 帧全程双手交叉抱胸，顺序为站立撇嘴、抬头移重心、抬脚、跺下、单眼闭合收尾。
- 不添加灰尘、地面线、冲击波、速度线、阴影、光晕或漂浮符号。
- 最终单格必须为 192 × 208，v2 图集必须为 1536 × 2288、8 列 × 11 行。
- 只允许第 4 行第 0–4 列发生视觉变化；第 4 行第 5–7 列保持全透明，其他行解码后的 RGBA 像素必须与旧图集完全一致。
- 当前目录不是 Git 仓库，因此计划中的交付记录使用 SHA-256 和 QA JSON，不执行 Git 提交。

---

### Task 1: 生成并验收 replacement jumping row

**Files:**
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/prompts/jumping-stomp.md`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/decoded/jumping.png`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/frames/jumping/00.png` 至 `04.png`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/jumping-review.json`

**Interfaces:**
- Consumes: 唯一角色参考 `reference-01.jpg`、已批准的 5 帧动作设计、色键 `#00FF00`。
- Produces: 一条完整的 Image Gen 动作条 `decoded/jumping.png`，以及 5 个透明 RGBA 帧供 Task 2 使用。

- [ ] **Step 1: 写入权威生成提示词**

提示词必须明确：横向 5 个分离的完整全身姿势、绿色纯色背景、双手抱胸贯穿全部帧、单脚跺地动作顺序、角色身份锁定和禁止特效。

- [ ] **Step 2: 使用一个隔离的轻量 worker 调用 Image Gen**

给 worker 仅提供：提示词文件和 `reference-01.jpg`。worker 必须返回：

```text
selected_source=/absolute/path/to/generated.png
qa_note=<确认 5 帧、抱胸、抬脚/跺下、无裁切和无特效>
```

- [ ] **Step 3: 复制生成结果并提取 5 帧**

Run:

```bash
PYTHON=/Users/wangxiao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
SKILL_DIR=/Users/wangxiao/.codex/skills/hatch-pet
"$PYTHON" "$SKILL_DIR/scripts/extract_strip_frames.py" \
  --decoded-dir "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/decoded" \
  --output-dir "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/frames" \
  --states jumping \
  --method auto
```

Expected: `frames/jumping/00.png` 至 `04.png` 均存在，尺寸均为 192 × 208。

- [ ] **Step 4: 运行逐帧结构检查**

Run:

```bash
"$PYTHON" "$SKILL_DIR/scripts/inspect_frames.py" \
  --frames-root "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/frames" \
  --json-out "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/jumping-review.json" \
  --states jumping \
  --require-components
```

Expected: JSON 中 `ok` 为 `true`，无裁切、空帧或多余分离组件错误。

### Task 2: 确定性替换第 4 行并证明其他行不变

**Files:**
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tools/replace_atlas_row.py`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tools/export_standard_frames.py`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tests/test_replace_atlas_row.py`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tests/test_export_standard_frames.py`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-pre-despill.png`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-repaired.png`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-repaired.webp`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/pixel-preservation.json`

**Interfaces:**
- Consumes: 旧 `final/spritesheet-extended.webp` 与 Task 1 的 5 个 RGBA 帧。
- Produces: 仅第 4 行发生变化的 v2 图集，以及逐行像素保持报告。

- [ ] **Step 1: 先写替换工具的失败测试**

测试创建一个 8 × 11 的合成 RGBA 图集和 5 个不同颜色的 192 × 208 帧，调用：

```python
replace_atlas_row(
    atlas_path=atlas_path,
    frames_dir=frames_dir,
    output_path=output_path,
    row_index=4,
    used_frames=5,
)
```

并断言：第 4 行第 0–4 列等于新帧、第 5–7 列透明、其余行逐像素等于输入图集。

- [ ] **Step 2: 运行测试并确认最初失败**

Run:

```bash
"$PYTHON" -m unittest "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tests/test_replace_atlas_row.py" -v
```

Expected: 因 `replace_atlas_row.py` 尚不存在或函数尚未定义而失败。

- [ ] **Step 3: 实现最小替换工具**

工具必须验证输入图集为 1536 × 2288、每帧为 192 × 208 RGBA；清空目标行后按列粘贴 5 帧，并输出 PNG。工具同时比较输入输出目标行之外的 RGBA 字节，把结果写为：

```json
{
  "ok": true,
  "row_index": 4,
  "outside_target_row_changed_pixels": 0,
  "unused_target_cells_nontransparent_pixels": 0
}
```

- [ ] **Step 4: 运行测试并确认通过**

Expected: `unittest` 返回 `OK`。

- [ ] **Step 5: 实现并测试标准帧导出工具**

`export_standard_frames.py` 必须按 v2 合同从 1536 × 2288 图集中裁出第 0–8 行的有效单元格，输出为 `<frames-root>/<state>/<NN>.png`；状态帧数固定为 `idle 6`、`running-right 8`、`running-left 8`、`waving 4`、`jumping 5`、`failed 8`、`waiting 6`、`running 6`、`review 6`。测试断言输出目录、数量、尺寸和像素都与合成图集对应单元格一致。

Run:

```bash
"$PYTHON" -m unittest "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tests/test_export_standard_frames.py" -v
```

Expected: `unittest` 返回 `OK`。

- [ ] **Step 6: 替换真实图集第 4 行**

Run:

```bash
"$PYTHON" "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tools/replace_atlas_row.py" \
  --atlas "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/final/spritesheet-extended.webp" \
  --frames-dir "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/frames/jumping" \
  --row-index 4 \
  --used-frames 5 \
  --output "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-pre-despill.png" \
  --report "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/pixel-preservation.json"
```

Expected: 报告 `ok: true` 且目标行之外变化像素为 0。

- [ ] **Step 7: 对包含新行的图集执行一次确定性色键边缘清理**

Run:

```bash
"$PYTHON" "$SKILL_DIR/scripts/despill_chroma_edges.py" \
  "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-pre-despill.png" \
  --output "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-repaired.png" \
  --webp-output "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-repaired.webp" \
  --chroma-key '#00FF00' \
  --json-out "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/chroma-despill.json"
```

Expected: `chroma-despill.json` 中 `ok: true`。

### Task 3: 重新生成 QA、验证并安装

**Files:**
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/validation.json`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/contact-sheet.png`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/frames-all/<state>/<NN>.png`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/previews/*.gif`
- Modify: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/final/spritesheet-extended.webp`
- Modify: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/package/tea-sandrone/spritesheet.webp`
- Modify: `/Users/wangxiao/.codex/pets/tea-sandrone/spritesheet.webp`
- Modify: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/qa/previews/jumping.gif`
- Modify: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/qa/contact-sheet-extended.png`
- Modify: `/Users/wangxiao/专项/desk pet/Codex桌宠配置与使用说明.md`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/back/jumping.gif`
- Create: `/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/back/jumping.gif.sha256`

**Interfaces:**
- Consumes: Task 2 的 repaired WebP 和 Task 1 的 jumping 帧。
- Produces: 已校验、已预览、已安装的新桌宠包。

- [ ] **Step 1: 运行 v2 图集校验**

Run:

```bash
"$PYTHON" "$SKILL_DIR/scripts/validate_atlas.py" \
  "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-repaired.webp" \
  --json-out "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/validation.json" \
  --chroma-key '#00FF00' \
  --require-v2
```

Expected: `ok: true`、1536 × 2288、8 × 11、无错误。

- [ ] **Step 2: 生成修复版总览图和 jumping GIF**

Run:

```bash
"$PYTHON" "$SKILL_DIR/scripts/make_contact_sheet.py" \
  "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-repaired.webp" \
  --output "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/contact-sheet.png"
"$PYTHON" "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/tools/export_standard_frames.py" \
  --atlas "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/final/spritesheet-repaired.webp" \
  --output-dir "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/frames-all"
"$PYTHON" "$SKILL_DIR/scripts/render_animation_previews.py" \
  --frames-root "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/frames-all" \
  --output-dir "/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/repair-jumping/qa/previews"
```

Expected: 总览图中第 4 行显示 5 帧抱胸跺脚；GIF 循环连续、无裁切和明显尺寸跳变。

- [ ] **Step 3: 进行独立视觉 QA**

独立 worker 只检查修复版总览和 `jumping.gif`，必须确认：5 帧均抱胸、第三帧抬脚、第四帧跺下、第五帧傲娇收尾，且没有坐姿、跳跃、地面特效或身份漂移。

- [ ] **Step 4: 备份旧 jumping GIF**

在覆盖任何原 QA 预览前，创建 `tea-sandrone-pet-run/back/`，把旧的 `qa/previews/jumping.gif` 原样复制为 `back/jumping.gif`，并将 `shasum -a 256` 结果写入 `back/jumping.gif.sha256`。复制后重新计算两者哈希，必须完全相同。

- [ ] **Step 5: 覆盖工作区和本机安装包**

先记录旧文件 SHA-256，再把通过 QA 的 WebP 同步到三个位置，并把新 GIF/总览同步到原 QA 位置。由于本机安装目录不在工作区，写入 `/Users/wangxiao/.codex/pets/tea-sandrone/` 时使用受控权限升级。

- [ ] **Step 6: 最终复验与文档更新**

对安装后的 `/Users/wangxiao/.codex/pets/tea-sandrone/spritesheet.webp` 再运行一次 `validate_atlas.py --require-v2`。确认 `back/jumping.gif` 与修复前哈希一致。在配置说明中把第 4 行描述更新为“双手抱胸的傲娇单次跺脚动画”，并记录修复日期 2026-07-23。
