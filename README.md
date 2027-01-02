# Tiny Rogues 简体中文汉化

适用于 Steam 版《Tiny Rogues》的非官方简体中文汉化补丁，覆盖菜单、职业、物品、技能、特质、教程、动态状态和多数剧情文本。

请先确认 Steam 分支。Alpha 使用游戏原生语言包，正式版使用内核补丁，两者不能混装。

## Alpha 原生语言包（当前最新）

[下载最新发行版（Alpha 27734119 R1）](https://github.com/mugenexus/TinyRogues-zh-CN/releases/latest) · [直接查看 ChineseSimplified.json](ChineseSimplified.json) · [详细安装与还原说明](ALPHA.md)

发行包已直接打包整合版 `ChineseSimplified.json`（共 9,352 个字段，适配 Steam Alpha Build 27734119，覆盖铁砧锻造/精工系统、拆解模式、香炉/提灯/遗物/种子/光环复数与新版环绕物/触发器模板，包含重复攻击伤害条件与【收获】机制标签修订，结合《小小肉鸽》简体中文社区汉化 R2），下载解压后直接复制到 `Tiny Rogues_Data\Content\Base\Languages` 与 `English.json` 并排即可，无需运行任何脚本或安装器。

<details>
<summary>历史正式版内核汉化（v1.6.1）及其构建说明</summary>

下方为旧正式版（非 Alpha 分支）离线内核汉化文档，不适用于 Alpha 原生语言包。

当前内核版：`1.6.1`

## 内核汉化

- **正式版使用离线内核汉化。** 不使用 BepInEx；旧动态版仅作为历史发行保留。
- 从 [v1.6.1 发行版](https://github.com/mugenexus/TinyRogues-zh-CN/releases/tag/v1.6.1) 下载 `TinyRogues_zh_CN_v1.6.1_kernel.zip`。退出游戏；若曾装动态版，请先卸载，确保游戏文件为匹配的原版。
- 解压到独立目录，在该目录执行 `python .\install.py "<Steam 游戏目录>"`。恢复原版时执行 `python .\install.py "<Steam 游戏目录>" --rollback`。Windows 下需要 Python；版本或文件哈希不匹配时不要强行覆盖。

游戏会在运行时拼接不少物品和技能说明，有些词还来自独立的显示路径，导致运行时翻译反复出现漏译、混排和语序问题。因此，源码版采用离线内核汉化，直接修订游戏资源和文本表。游戏更新后需要重新校验底包；少数动态生成的英文名称仍待处理。

- 术语对齐社区版：Charm 为「符咒」，Talisman 为「护符」，状态效果 Charm 仍为「魅惑」；Luck、Magic Find、Treasure Find 分别为「幸运」「珍品率」「掉宝率」。
- [内核构建脚本](legacy/build_kernel_preview.py) 使用已解码的社区 9.14 离线补丁作为底包，并检查资源与文本表。仓库不附带游戏文件或社区底包。

## 构建与校验

安装 Python 3.11 或更新版本及 `UnityPy`，准备与社区 9.14 补丁匹配的原版 Steam 游戏目录、社区 ZIP 和已解码的补丁目录。

```powershell
python .\build_kernel_preview.py "<原版游戏目录>" "<社区补丁 ZIP>" "<已解码补丁目录>" ".\dist\kernel-preview"
python .\package_kernel_release.py "<原版游戏目录>" "<社区补丁 ZIP>" "<已解码补丁目录>" "<当前已汉化的 Steam 游戏目录>" ".\dist\TinyRogues_zh_CN_v1.6.1_kernel.zip"
```

两个输出路径均须不存在。发行打包脚本会比较当前 Steam 安装，并在临时目录试装和回滚，不会覆盖游戏目录。

新增修订包含 100 处补译、宝藏岩石提示语序修正、54 处 Tick 术语修订、76 处「护符」旧称恢复、Deprived「无用之人」译名（5 个字段）、伤害百分比与详情说明、附加伤害类型名称漏译修复、菜单数字与额外等级显示修正，以及 29 项回归。补译规则、无需启动游戏的回归检查，以及基于官方 1.6.0 副本的逐对象校验见 [离线验证说明](legacy/OFFLINE_VALIDATION.md)，用词依据与语境修订见 [术语复查](legacy/TERMINOLOGY_REVIEW.md)。上述修订已纳入 1.6.1。维护和版本迁移见[交接文档](legacy/HANDOFF.md)。

</details>

<details>
<summary>历史动态汉化版（BepInEx）及其维护说明</summary>

下方为旧动态版文档，不适用于内核版。

## 1.5.32 版本亮点

- 补齐全部 108 个元进度节点，以及风之步、旋刃、银河套装、灵魂商店等实机新增文本
- 修复文字方框、房间属性提示错位和地面掉落详情中英混排；身上装备界面保持原样
- 支持彩色逐字文本、局部翻译后的富文本和嵌套字号标签继续命中完整中文
- 补译魔法口袋及其他实机漏翻，参考社区人工校对版补全装备名称、特质和说明
- 主词库采用社区校对后的武器附魔、符咒、装备名和效果说明
- 修正商店价格门槛、房间尺寸和触发条件等机制说明，装备效果仅在原文明确写明时显示「每级」
- 补齐投弹手、状态旁栏、皇家军械库、套装说明与商人报价，并缩小负重惩罚旁栏字号
- 补译警长套装、格斗家、马戏团套装等实机漏翻，加入无需随机刷道具的固定文本回归样本
- 补齐猎鹰同伴说明、附魔词条、物品名及对白，审计单独识别已翻译报价的逐字显示前缀

## 功能

- 菜单、职业、物品、技能、精通、余烬、世界层和多数剧情文本汉化
- 支持 TextMesh Pro 富文本、颜色标签、图标、变量和占位符
- 针对逐字显示的教程与 NPC 对话提供运行时前缀匹配
- 不修改 `Tiny Rogues_Data`、`GameAssembly.dll` 或游戏可执行文件

## 安装

1. 从 GitHub Releases 下载发布压缩包。
2. 退出游戏。
3. 将压缩包内容解压到 Tiny Rogues 游戏根目录。
4. 启动游戏。首次启动 BepInEx 可能需要等待一段时间。

默认游戏目录通常为：

```text
...\SteamLibrary\steamapps\common\Tiny Rogues
```

补丁依赖 BepInEx 6 IL2CPP 和 XUnity.AutoTranslator。发布压缩包已包含经过验证的版本。

## 卸载

如果没有安装其他 BepInEx 模组，可删除本补丁添加的 `BepInEx`、`dotnet`、`doorstop_config.ini`、`.doorstop_version`、`winhttp.dll` 和 `arialuni_sdf_u2019`。

如果还在使用其他 BepInEx 模组，请仅删除：

```text
BepInEx\plugins\TinyRogues.TmpFallback
BepInEx\Translation\zh
BepInEx\config\AutoTranslatorConfig.ini
arialuni_sdf_u2019
```

## 构建动态汉化发行包

要求：

- PowerShell 5.1 或更高版本
- .NET SDK
- 已完成首次初始化的 BepInEx 6 IL2CPP 游戏目录
- BepInEx `be.759` 压缩包
- XUnity.AutoTranslator `5.6.1` IL2CPP 压缩包
- 可显示中文的 TextMesh Pro 字体 AssetBundle

编译运行时插件：

```powershell
dotnet build .\TinyRogues.TmpFallback\TinyRogues.TmpFallback.csproj `
  -c Release `
  -p:TinyRoguesDir="D:\SteamLibrary\steamapps\common\Tiny Rogues"
```

生成补丁目录：

```powershell
.\build_patch.ps1 `
  -FontBundlePath "C:\path\to\arialuni_sdf_u2019"
```

输出目录为 `TinyRogues_zh_patch`。

## 发布

更新 README 和 CHANGELOG、构建并验证补丁、提交推送后执行：

```powershell
.\publish_release.ps1 -DryRun
.\publish_release.ps1
```

脚本会自动读取当前版本和 CHANGELOG，压缩 `TinyRogues_zh_patch`，并创建对应的 GitHub Release。

## 翻译数据

主词库为 `translations_zh.csv`，保留原文 key、来源路径和行号。运行时补充规则位于：

- `runtime_overrides_zh.txt`
- `runtime_plugin_overrides_zh.txt`
- `runtime_regex_zh.txt`
- `runtime_fragments_zh.txt`
- `runtime_item_fragments_zh.txt`
- `runtime_dialogue_overrides_zh.txt`

翻译时不得改动变量、控制符、颜色代码、换行符、图标标签和占位符。

完整版本记录见 [CHANGELOG.md](CHANGELOG.md)。

</details>

## 说明

这是社区制作的非官方汉化，与游戏开发者或发行商无关。游戏更新后可能出现新增文本或匹配失效，请通过 Issue 提交截图和出现位置。

部分译文参考了[社区人工校对版 v1.6.3](https://www.bilibili.com/opus/1232299350767435776)。
