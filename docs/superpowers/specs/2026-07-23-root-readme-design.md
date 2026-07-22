# 根目录 README 设计规格

## 目标

将根目录 `README.md` 从一句项目简介扩展为面向普通用户的项目入口。用户应能在不理解图集生成流程的情况下，快速找到安装包、完成 Codex 桌宠安装、刷新并唤醒桌宠，同时理解主要目录用于什么。

## 目标读者

主要面向希望直接安装和使用“茶会桑多涅”桌宠的普通用户。生成、修复、像素校验和提示词等维护信息只提供路径说明，不在 README 中展开。

## 内容结构

README 按以下顺序组织：

1. 项目名称、桌宠简介与当前格式信息。
2. 使用现有 `jumping.gif` 展示动画预览。
3. 快速安装：把 `package/tea-sandrone` 复制到 Codex 本机 pets 目录。
4. 启用方法：在 `Settings → Pets` 点击 `Refresh`、选择桌宠，并使用 `/pet` 唤醒。
5. 根目录结构说明：详细文档、原始参考图、工作目录与设计/计划文档。
6. `tea-sandrone-pet-run` 主要目录说明：`package`、`final`、`qa`、`references`、`back`、`repair-jumping`。
7. 常用文件速查：可安装包、最终图集、动画预览、旧版备份和验证报告。
8. 更新与缓存处理：刷新、重新选择、收起后再次唤醒。
9. 注意事项与详细文档链接。

## 链接与路径策略

- README 内部使用仓库相对路径，确保项目移动或上传到 Git 仓库后链接仍可用。
- 详细安装、状态行映射、校验和故障排查统一链接到根目录 `Codex桌宠配置与使用说明.md`。
- 动画预览使用 `tea-sandrone-pet-run/qa/previews/jumping.gif`。
- 不在 README 中写死当前用户的绝对目录；仅在安装命令中使用通用的 `${CODEX_HOME:-$HOME/.codex}`。

## 普通用户操作路径

用户从 README 进入后，最短操作路径为：

1. 找到 `tea-sandrone-pet-run/package/tea-sandrone/`。
2. 将该目录中的 `pet.json` 和 `spritesheet.webp` 一起复制到 `${CODEX_HOME:-$HOME/.codex}/pets/tea-sandrone/`。
3. 在 Codex 的 `Settings → Pets` 中点击 `Refresh`。
4. 选择“茶会桑多涅”，输入 `/pet` 唤醒。

## 边界

- 不复制详细文档中的完整状态映射、校验字段和故障排查内容。
- 不修改任何宠物配置、图集、GIF 或安装文件。
- 不承诺网页端、IDE 扩展或所有终端均支持本机 v2 桌宠。
- 明确提醒不要单独复制图集、不要更改图集尺寸，也不要遗漏 `pet.json`。

## 验证

完成 README 后执行以下检查：

- Markdown 相对链接指向的本地文件均存在。
- 安装包同时包含 `pet.json` 和 `spritesheet.webp`。
- README 中的图集规格与现有 `pet.json`、验证报告一致。
- README 不包含当前 Mac 用户目录等不可移植的绝对路径。
- `git diff --check` 无空白错误。
