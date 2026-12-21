# Tiny Rogues 简体中文 Alpha 27557577 R1

仅适用于 Steam Alpha 构建 27557577，不适用于正式版。请下载发行附件 `TinyRogues_zh_CN_alpha_27557577_r1.zip`，解压后按以下步骤直接安装。

本发行包已直接打包整合版 `ChineseSimplified.json`（共翻译 8,768 个字段），无需再手动运行脚本合并。

## 更新内容

- **适配 Steam Alpha Build 27557577（新增 18 条文本）**：
  - 交互提示：`购买并使用`、`购买并装备`、`打开`、`解锁`、`使用`。
  - UI 与设置：提示框翻页按钮（`打开提示 / 关闭提示 / 下一页`）、新增设置项「始终显示瞄准指示器」及说明、按键绑定冲突与解绑确认提示。
  - 效果与格式：投斧「改为视为双手攻击」、月牙连续命中衰减提示、击杀亡灵敌人计数、免疫总计格式。
- **术语微调与联动统一**：`Point Blank` → **零点射击**、`Mind Over Matter` → **心胜于物**、`Parry` → **弹反**、`Hide In Bush` → **藏身草丛**、`Lightning Shock` → **感电冲击**、`Focus Sash` → **气势披带**、`Mark` → **印记**、`PlayerPoisoned` → **中毒**、`Gas Explosion` → **毒气爆炸**。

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
