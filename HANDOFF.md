# 维护交接：1.6.1

基线为 main 的 1a5f208（含 PR #4）。旧工作区可能落后且包含其他游戏，接手请从 GitHub 新克隆。补丁版本号不等同于游戏版本。

## 修订入口

- build_kernel_preview.py 校验底包，修改 Unity 资源、IL2CPP 字面量和原生显示路径。说明歧义查 kernel_tooltip_clarity.py；伤害类型与奖励选项分别查 kernel_damage_type_display.py、kernel_reward_choice_display.py；数字排版查 kernel_font_alignment.py。
- 先看 TERMINOLOGY_REVIEW.md，再核对 kernel_preferred_terms.py 和最终生成文本。力量对应最大伤害；装备 Charm 是符咒，Talisman 是护符，状态 Charm 是魅惑。幸运、珍品率、掉宝率分开。不要混淆灼烧与焦灼、空生命容器与按已损失生命计算的加成。
- 随机物品用固定样本复现。检查参数本身是否已带单位，如对象 53266 的 (chance)。不要通过每帧改共享提示框尺寸解决重叠。

## 构建与发布

按 README 构建，详见 OFFLINE_VALIDATION.md。仓库不包含原版、社区包和解码资源。维护机旧工作区 dist 下的 kernel-release-vanilla 和 kernel-9.14-result 分别为原版副本和解码资源。

1.6.1 构建时原社区 ZIP 缺失，使用 1.6.0 发行包的安装器、清单和七个匹配的差分，另从原版与本地解码资源重建 resources.assets 和 global-metadata.dat 的输入差分。重建输入不是原始 ZIP，需单独保留。35 个基线文件中，预览与 Steam 仅 resources.assets 不同，逐对象比较仅 53266 文案不同。打包使用已比对的预览作参考，临时安装及回滚通过，未实机验证。

发布只上传 package_kernel_release.py 输出的差分 ZIP。旧 publish_release.ps1 仅用于动态版。历史动态审计依次运行 audit_translations.py、audit_runtime_coverage.py、audit_runtime_residuals.py；本次分别为 0 项、11 项未覆盖、25 项残留候选，不代表内核版覆盖率。

## 下一版

Alpha 未验证。先独立备份并记录新版本原始哈希，重新核对资源对象、元数据索引、字体和原生显示位置；只迁移原文与上下文匹配的规则。不要直接套旧差分。实机重点检查特质侧栏、伤害范围、随机奖励和多行节点。存档迁移交给游戏内功能。
