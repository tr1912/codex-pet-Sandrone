# Codex 桌宠配置与使用说明

本文说明如何在 Codex/ChatGPT 桌面应用中配置本项目生成的桌宠“茶会桑多涅”，以及如何验证、更新和排查安装问题。

## 当前成品

本项目已经将桌宠安装到当前 Mac：

```text
/Users/wangxiao/.codex/pets/tea-sandrone/
├── pet.json
└── spritesheet.webp
```

当前安装状态：

- 桌宠 ID：`tea-sandrone`
- 显示名称：`茶会桑多涅`
- 精灵格式：WebP，RGBA 透明背景
- 精灵版本：v2
- 图集尺寸：1536 × 2288
- 网格：8 列 × 11 行
- 单格尺寸：192 × 208
- 校验结果：通过，无错误、无警告
- `jumping` 动作：双手抱胸、傲娇抬头、抬脚跺下，并以单眼闭合的傲娇表情收尾

项目目录中还保留了一份可重新安装的备份：

```text
/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/package/tea-sandrone/
├── pet.json
└── spritesheet.webp
```

## 在 Codex 桌面应用中启用

1. 打开 Codex/ChatGPT 桌面应用。
2. 打开左下角个人资料菜单，选择 **Pets**；也可以进入 **Settings → Pets**。
3. 点击 **Refresh**，让应用重新扫描本机安装的自定义桌宠。
4. 在列表中选择 **茶会桑多涅**。
5. 在对话中输入 `/pet`，或打开命令菜单并选择 **Wake Pet**，唤醒浮动桌宠。

再次输入 `/pet`，或在 **Settings → Pets**/命令菜单中选择 **Tuck Away Pet**，可以隐藏桌宠。桌面应用会保留上次选择的桌宠和位置。

官方说明：[Pets](https://learn.chatgpt.com/docs/pets?surface=app)

## 手动安装到另一台电脑

将整个 `tea-sandrone` 文件夹复制到 Codex 的本地桌宠目录，不能只复制图集文件。

macOS/Linux 的默认位置：

```text
${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/
```

在另一台 Mac 上，可以进入本项目目录后执行：

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone"
cp "tea-sandrone-pet-run/package/tea-sandrone/pet.json" \
  "${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/pet.json"
cp "tea-sandrone-pet-run/package/tea-sandrone/spritesheet.webp" \
  "${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/spritesheet.webp"
```

复制完成后，回到 **Settings → Pets**，点击 **Refresh** 并选择该桌宠。

## `pet.json` 配置

本项目使用的配置如下：

```json
{
  "id": "tea-sandrone",
  "displayName": "茶会桑多涅",
  "description": "以端茶为日常形态、会傲娇互动并在任务成功后享用蛋糕的桑多涅 Q 版桌宠。",
  "spriteVersionNumber": 2,
  "spritesheetPath": "spritesheet.webp"
}
```

字段含义：

| 字段 | 说明 |
| --- | --- |
| `id` | 本机桌宠的稳定唯一 ID，建议只使用小写字母、数字和连字符；文件夹名与它保持一致。 |
| `displayName` | 在 Pets 选择器中显示的名称。 |
| `description` | 桌宠简介。 |
| `spriteVersionNumber` | 精灵图协议版本。本项目必须为 `2`；省略时可能按 v1 解析。 |
| `spritesheetPath` | 相对于 `pet.json` 的图集文件名。本项目为同目录下的 `spritesheet.webp`。 |

不要把 `spriteVersionNumber` 改成 `1`。本项目的 1536 × 2288、8 × 11 图集是 v2 格式；v1 使用不同的行数和状态布局。

## 本桌宠的状态布局

图集未使用的格子必须保持全透明。当前 v2 图集包含以下状态：

| 行号（从 0 开始） | Codex 状态 | 帧数 | 本项目动画 |
| ---: | --- | ---: | --- |
| 0 | `idle` | 7 | 端茶、把茶具送到嘴边、脸颊出现腮红、黄色星星闪动。 |
| 1 | `running-right` | 8 | 向右移动。 |
| 2 | `running-left` | 8 | 向左移动。 |
| 3 | `waving` | 4 | 鼠标互动时的傲娇动作。 |
| 4 | `jumping` | 5 | 双手抱胸、傲娇抬头，抬脚跺下后以单眼闭合、另一眼略向下看的表情收尾。 |
| 5 | `failed` | 8 | 任务失败时皱眉、侧脸。 |
| 6 | `waiting` | 6 | 需要批准或输入时等待；手不撑脸。 |
| 7 | `running` | 6 | 任务进行中歪头、手撑脸思考并缓慢眨眼。 |
| 8 | `review` | 6 | 任务完成后端蛋糕、叉取蛋糕、进食并露出开心表情和闪烁星星。 |
| 9 | `look-000-to-157.5` | 8 | 前半圈方向注视帧。 |
| 10 | `look-180-to-337.5` | 8 | 后半圈方向注视帧。 |

Codex 桌宠状态对应关系：

- **Running**：对话正在工作，对应本项目的思考动画。
- **Needs input**：需要权限、回答或其他决定，对应等待动画。
- **Ready**：任务完成且有未读活动，对应蛋糕庆祝动画。
- **Blocked**：任务失败或遇到系统错误，对应皱眉侧脸动画。

## 更新或替换桌宠

如果重新生成了图集：

1. 保留相同的 `id` 和目录名。
2. 用新文件替换 `spritesheet.webp`。
3. 如果尺寸或协议版本改变，同步修改 `spriteVersionNumber`。
4. 在 **Settings → Pets** 中点击 **Refresh**。
5. 重新选择桌宠；若浮动桌宠仍显示旧帧，先 **Tuck Away Pet**，再用 `/pet` 唤醒。

建议先保留旧图集的备份，再覆盖已安装文件。

## 校验成品

本次生成已经完成确定性校验。报告位于：

```text
/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/final/validation-installed.json
```

质量检查汇总：

```text
/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/qa/run-summary.json
```

视觉预览图：

```text
/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/qa/contact-sheet-extended.png
/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/qa/look-directions.png
```

旧版 `jumping.gif` 已单独备份，更新预览时不会覆盖：

```text
/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/back/jumping.gif
/Users/wangxiao/专项/desk pet/tea-sandrone-pet-run/back/jumping.gif.sha256
```

如需重新运行 `hatch-pet` 的图集校验，可执行：

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/hatch-pet/scripts/validate_atlas.py" \
  "${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/spritesheet.webp" \
  --json-out "./tea-sandrone-validation.json" \
  --chroma-key '#00FF00' \
  --require-v2
```

成功时，报告中的关键字段应为：

```json
{
  "ok": true,
  "format": "WEBP",
  "mode": "RGBA",
  "columns": 8,
  "rows": 11,
  "sprite_version_number": 2,
  "width": 1536,
  "height": 2288,
  "transparent_rgb_residue_pixels": 0,
  "errors": [],
  "warnings": []
}
```

## 常见问题

### Pets 列表中没有出现

- 确认目录是 `${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/`。
- 确认 `pet.json` 和 `spritesheet.webp` 位于同一目录。
- 确认 JSON 中 `spritesheetPath` 的大小写与实际文件名一致。
- 在 **Settings → Pets** 中点击 **Refresh**。
- 如仍未出现，退出并重新打开桌面应用后再次刷新。

### 动画错行、动作不符合状态

优先确认 `spriteVersionNumber` 为 `2`，图集为 1536 × 2288，且没有被图片编辑器缩放或裁切。

### 出现绿色背景或绿色边缘

图集需要 RGBA 真透明背景。不要把绿色抠图底色作为不透明像素保存；重新运行校验并检查 `opaque_chroma_key_pixels`、`chroma_fringe_pixels` 和 `transparent_rgb_residue_pixels`。

### 网页端无法直接使用这个 v2 文件

桌面应用本机自定义宠物与网页上传不是同一安装流程。官方网页上传当前要求透明 PNG/WebP、1536 × 1872、最大 20 MiB；本项目是桌面本机安装使用的 v2 图集，尺寸为 1536 × 2288。不要直接把本文件当作网页 v1 图集上传。

### IDE 扩展中看不到宠物

Codex IDE 扩展目前不提供宠物选择器或浮动桌宠。请使用 Codex/ChatGPT 桌面应用，或在兼容终端中使用 Codex CLI。

### 活动文字跑到玻璃框外，玻璃框遮住宠物

如果活动标题、进度文字和加载图标出现在玻璃框上方，而玻璃框本身压在宠物头部，这不是 `pet.json`、图集尺寸或动画行映射可以控制的效果。活动文字和玻璃材质背景由 Codex 桌面应用的浮层分别布局；二者错位表示浮层测量状态没有同步。

在当前 Mac 的 Codex `26.715.72359` 中，出现该现象后本机日志连续记录了 `ResizeObserver loop completed with undelivered notifications`，与截图中的内容层/背景层错位一致。建议按以下顺序恢复：

1. 点击活动框右上角的向下箭头，先收起活动托盘。
2. 在 Codex 对话中输入 `/pet` 隐藏桌宠，再输入一次 `/pet` 重新唤醒。
3. 如果宠物曾被放到很大，拖动宠物的缩放手柄，把宽度恢复到接近默认大小。当前应用内部默认宽度为 112 像素，可调范围为 80–224 像素；最大尺寸会明显放大活动框与高挑角色的重叠。
4. 如果文字和玻璃框仍然分离，使用 `Command-Q` 完全退出 Codex/ChatGPT 桌面应用，再重新打开。
5. 回到 **Settings → Pets**，点击 **Refresh**，重新选择 **茶会桑多涅** 并用 `/pet` 唤醒。

如果重新启动后仍能稳定复现，应通过应用内反馈报告 Codex 浮层布局问题，并附上截图、应用版本以及上述 `ResizeObserver` 错误。仅缩放或重排 `spritesheet.webp` 不能修复文字与玻璃框分离；它最多只能减轻角色被框遮住的程度。

## Codex CLI 中使用

在交互式 Codex CLI 会话中：

- 输入 `/pets` 或 `/pet` 打开桌宠选择器。
- 输入 `/pets ` 后选择具体宠物。
- 输入 `/pets off` 关闭终端桌宠。

终端桌宠需要 iTerm2 3.6 或更高版本，或者支持 Kitty graphics/Sixel 的终端；在 tmux 和 Zellij 中不可用。

## 参考

- [OpenAI Pets 官方说明](https://learn.chatgpt.com/docs/pets?surface=app)
- [ChatGPT 桌面应用设置](https://learn.chatgpt.com/docs/reference/settings#pets)
- 本文依据 2026-07-22 拉取的 Codex 官方手册，以及 2026-07-23 本机 `hatch-pet` v2 校验结果编写。
