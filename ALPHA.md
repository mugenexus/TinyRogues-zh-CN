# Tiny Rogues 简体中文 Alpha 27540427 R1

仅适用于 Steam Alpha 构建 27540427，不适用于正式版。请下载发行附件 `TinyRogues_zh_CN_alpha_27540427_r1.zip`，解压后按以下步骤直接安装。

本发行包已直接打包整合版 `ChineseSimplified.json`（共翻译 8,750 个字段），无需再手动运行脚本合并。

## 更新内容

- **适配 Steam Alpha Build 27540427**：补译护士「补充药瓶」服务与对白、随机药水「仅保留增益」效果、「消耗品」奖励及掉落表、`Generic`（通用），并适配宝藏岩石（`TreasureRock`）的新单复数结构。
- **补齐全部 113 条嵌套漏翻**：补齐 54 对 `EffectDescriptions` 单复数模板（投射物/激光/连锁、同伴与环绕物、周期/移动触发、武器特性与强化、状态层数、伤害与掉落物生成等）及 5 条关键词词形。
- **术语统一与消歧**：
  - 生命体系统一为 **生命之心**（`Heart`）、**玻璃之心**（`Glass Heart`）、**玻璃之心容器**（`Glass Heart Container`）、**沉灰之心**（`Grey Heart`）。
  - 区分主职业与副职：`Job` 统一译作 **副职**；修正 `Handling`（握持方式）、`Body Armor`（胸甲）、`Gloom`（黯蚀）、`Arcade`（街机厅）、`Payoff`（收割）等术语。
  - 区分跨类别撞名项：符咒「灵魂羁绊 / 黄金羁绊」、套装「灵魂协定」、技能「寒冰屏障」、事件「巨型冰块」、特质「灵动 / 巧匠」。
- **中文可读性润色**：重写 75 条英文倒装腔、强行括注和生硬被动句式，使局内效果说明更符合中文阅读习惯。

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
