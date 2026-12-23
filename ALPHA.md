# Tiny Rogues 简体中文 Alpha 27606871 R1

仅适用于 Steam Alpha 构建 27606871，不适用于正式版。请下载发行附件 `TinyRogues_zh_CN_alpha_27606871_r1.zip`，解压后按以下步骤直接安装。

本发行包已直接打包整合版 `ChineseSimplified.json`（共翻译 8,804 个字段），无需再手动运行脚本合并。

## 更新内容

- **适配 Steam Alpha Build 27606871（新增 24 键 / 23 条文本，移除 3 个旧键）**：
  - 新增伙伴首领奖励（`CompanionReward` / `CompanionBossReward`）与 4 个状态名：**全身而退**（`Clean Getaway`）、**补偿**（`Compensation`）、**涌流**（`Flux`）、**疾步**（`Stride`）。
  - 补译 16 条新效果说明：异常积累量、近距离攻击加成、光环属性加成、集束爆炸全额伤害提示、通关楼层层数减半提示、战斗中移动格数触发、荆棘施加层数、结算频率作用于/转化为魔法攻速与蓄力速度、手镯收藏特质、徒手与技能必定连击、攻击粉碎一击概率等。
  - 移除已废弃的 3 个旧键。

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
