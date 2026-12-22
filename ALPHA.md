# Tiny Rogues 简体中文 Alpha 27582116 R1

仅适用于 Steam Alpha 构建 27582116，不适用于正式版。请下载发行附件 `TinyRogues_zh_CN_alpha_27582116_r1.zip`，解压后按以下步骤直接安装。

本发行包已直接打包整合版 `ChineseSimplified.json`（共翻译 8,784 个字段），无需再手动运行脚本合并。

## 更新内容

- **适配 Steam Alpha Build 27582116（新增 17 条、改写 2 条、移除 1 条）**：
  - 新增商店门牌说明（金币/废料/灵魂购买物品）及 `闪避！` 飘字提示。
  - 补译精通开局货币、第 1 层必出金币武器商店、万事通骰子奖励、拆解废料加成、商店购买/好感触发、房间障碍物条件、击杀精英与摧毁永久障碍物收获条件，以及被劫掠的宝箱怪检视说明。
  - 同步更新 `Flowey` 与 `Pteroduck` 的新检视说明与标签结构，移除旧键 `LockpickingInstructions`。
- **术语联动与润色（含前序微调）**：`Parry` → **弹反**、`Hide In Bush` → **藏身草丛**、`Lightning Shock` → **感电冲击**、`Focus Sash` → **气势披带**、`Mark` → **印记**、`PlayerPoisoned` → **中毒**、`Gas Explosion` → **毒气爆炸**。

## 安装步骤

1. 完全退出游戏，在 Steam 中浏览游戏本地文件，打开 `Tiny Rogues_Data\Content\Base\Languages`。
2. 如已有 `ChineseSimplified.json`，先将其备份到游戏目录外。
3. 将解压得到的 `ChineseSimplified.json` 复制到该目录，与 `English.json` 并排，切勿覆盖英文文件。
4. 启动游戏，在 `Options → UI → Language` 选择简体中文。画面设置中推荐 `Renogare`，缺字时可尝试 `Unifont`。

## 卸载方式

在游戏内切回英语，完全退出游戏，移走 `ChineseSimplified.json` 并恢复原备份即可。

## 致谢与说明

- 感谢《小小肉鸽》简体中文社区汉化 R2 提供的补充译文。
- 已完成全量静态校验（占位符/富文本标签 0 误差），未逐项实机验证；如游戏版本不符请勿强行替换。
