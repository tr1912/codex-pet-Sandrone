# 茶会桑多涅 Codex 桌宠

这是使用角色参考图生成的“茶会桑多涅”Q 版 Codex 桌宠。当前成品使用 Codex 本机自定义桌宠 v2 格式，包含喝茶、傲娇互动、思考、等待、失败和蛋糕庆祝等动画。

- 桌宠 ID：`tea-sandrone`
- 显示名称：`茶会桑多涅`
- 图集规格：WebP、RGBA、1536 × 2288、8 × 11 网格
- 单格尺寸：192 × 208

![傲娇跺脚动画](./tea-sandrone-pet-run/qa/previews/jumping.gif)

## 快速安装

项目已经准备好可直接安装的目录：

```text
tea-sandrone-pet-run/package/tea-sandrone/
├── pet.json
└── spritesheet.webp
```

在 macOS 或 Linux 中，从项目根目录执行：

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone"
cp "tea-sandrone-pet-run/package/tea-sandrone/pet.json" \
  "${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/pet.json"
cp "tea-sandrone-pet-run/package/tea-sandrone/spritesheet.webp" \
  "${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/spritesheet.webp"
```

安装后：

1. 打开 Codex/ChatGPT 桌面应用。
2. 进入 **Settings → Pets**，点击 **Refresh**。
3. 选择 **茶会桑多涅**。
4. 在对话中输入 `/pet` 唤醒桌宠。

再次输入 `/pet` 可以收起桌宠。若更新后仍显示旧动画，先收起桌宠，再刷新并重新选择一次。

Linux/终端用户可阅读完整说明中的 [Codex CLI 中使用](./Codex桌宠配置与使用说明.md) 一节。

## 目录说明

```text
.
├── README.md                         # 项目入口和快速使用方法
├── Codex桌宠配置与使用说明.md         # 完整配置、状态映射、校验和故障排查
├── 微信图片_*.jpg                    # 最初提供的角色参考素材
├── docs/                             # 设计规格和实施计划，普通用户可以忽略
└── tea-sandrone-pet-run/             # 桌宠成品、安装包、预览和生成记录
```

`tea-sandrone-pet-run/` 中的主要目录：

| 目录 | 用途 |
| --- | --- |
| `package/tea-sandrone/` | 可直接复制到 Codex pets 目录的安装包。 |
| `final/` | 最终 v2 图集和校验报告。 |
| `qa/` | 动画 GIF、完整接触表和质量检查报告。 |
| `references/` | 生成桌宠时整理后的参考图。 |
| `back/` | 被替换文件的备份；当前保存旧版 `jumping.gif` 及其 SHA-256。 |
| `repair-jumping/` | 傲娇跺脚动作修复过程的中间文件和测试，普通用户无需使用。 |

## 常用文件

| 需要的内容 | 文件位置 |
| --- | --- |
| 可安装配置 | [`tea-sandrone-pet-run/package/tea-sandrone/pet.json`](./tea-sandrone-pet-run/package/tea-sandrone/pet.json) |
| 可安装图集 | [`tea-sandrone-pet-run/package/tea-sandrone/spritesheet.webp`](./tea-sandrone-pet-run/package/tea-sandrone/spritesheet.webp) |
| 最终图集 | [`tea-sandrone-pet-run/final/spritesheet-extended.webp`](./tea-sandrone-pet-run/final/spritesheet-extended.webp) |
| 动作总览图 | [`tea-sandrone-pet-run/qa/contact-sheet-extended.png`](./tea-sandrone-pet-run/qa/contact-sheet-extended.png) |
| 动画 GIF | [`tea-sandrone-pet-run/qa/previews/`](./tea-sandrone-pet-run/qa/previews/) |
| 旧版跺脚动作备份 | [`tea-sandrone-pet-run/back/jumping.gif`](./tea-sandrone-pet-run/back/jumping.gif) |
| v2 校验报告 | [`tea-sandrone-pet-run/final/validation-extended.json`](./tea-sandrone-pet-run/final/validation-extended.json) |

## 更新桌宠

更新图集时，保持目录名和 `tea-sandrone` ID 不变，同时替换安装目录中的 `spritesheet.webp`。然后进入 **Settings → Pets** 点击 **Refresh** 并重新选择桌宠；如仍有缓存，用 `/pet` 收起后再次唤醒。

## 注意事项

- 不要只复制 `spritesheet.webp`；`pet.json` 必须与它位于同一目录。
- 不要缩放或裁切图集。当前 v2 图集必须保持 1536 × 2288。
- 本项目主要用于支持本机自定义 Pets 的 Codex/ChatGPT 桌面应用。
- 更完整的安装说明、动画状态对应关系、校验方法和故障排查，请阅读 [《Codex 桌宠配置与使用说明》](./Codex桌宠配置与使用说明.md)。
