# Tiny Rogues 简体中文 Alpha 27651112 R1

仅适用于 Steam Alpha 构建 27651112，不适用于正式版。请下载发行附件 `TinyRogues_zh_CN_alpha_27651112_r1.zip`，解压后按以下步骤直接安装。

本发行包已直接打包整合版 `ChineseSimplified.json`（共翻译 9,659 个字段），无需再手动运行脚本合并。

## 更新内容

- **适配 Steam Alpha Build 27651112（新增 41 键，0 移除）**：
  - 恢复开发者办公室彩蛋的 34 条对白（Gornhoth、无薪实习生电脑、RubyDev、Thorce）与 7 个电脑/幻影实体名。
- **动态拼接模板全面修复与润色（含前序优化）**：
  - 彻底清理 130+ 条动态拼接模板中的重复「每」字叠字（如「每你拥有的每个…」「每有拥有 1 个…」）、多余量词「个」（如「拾取力量个拾取物」「召唤悲誓者个伙伴」）及后置条件倒装句式。
  - 术语精简与微调：`Glass Heart Container` → **玻璃容器**、`Mirror of Reflection` → **复映之镜**、`Tiamat` → **提亚马特**，并润色工坊提示与火术师简介。
- 全量静态校验通过：**占位符 / 富文本标签 0 误差、括号 0 不平衡、0 空译文**。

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
