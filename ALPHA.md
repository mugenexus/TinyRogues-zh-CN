# Tiny Rogues 简体中文 Alpha 27520478 R1

仅适用于 Steam Alpha 构建 27520478，不适用于正式版。请下载发行附件 TinyRogues_zh_CN_alpha_27520478_r1.zip，解压到独立目录。

## 直接安装

1. 完全退出游戏，在 Steam 中浏览游戏本地文件，打开 `Tiny Rogues_Data\Content\Base\Languages`。
2. 如已有 ChineseSimplified.json，先将其备份到游戏目录外。将解压得到的 ChineseSimplified.json 复制到该目录，与 English.json 并排，切勿覆盖英文文件。
3. 启动游戏，在 Options → UI → Language 选择简体中文。画面设置中推荐 Renogare，缺字时尝试 Unifont。

独立版已翻译 6,401 个字段，部分效果说明和对白仍为英文。卸载时切回英语，退出游戏，移走中文文件并恢复原备份。

## 可选：合并社区 R2

感谢《小小肉鸽》简体中文社区汉化 R2。发行包不包含该社区作品。若已有「小小肉鸽_简体中文汉化_Alpha_一键安装-初版.zip」，可用 Python 3.11+ 在解压目录打开 PowerShell，按实际路径运行：

```powershell
python .\build_alpha_language.py "D:\SteamLibrary\steamapps\common\Tiny Rogues\Tiny Rogues_Data\Content\Base\Languages\English.json" .\merged --community-r2 "$HOME\Downloads\小小肉鸽_简体中文汉化_Alpha_一键安装-初版.zip"
```

工具只读取 ZIP 内的手动安装语言文件，不运行 EXE。保留独立版译文，按键名和词形补充 2,226 个字段，共 8,627 个。安装时改用 merged 目录中的 ChineseSimplified.json。已安装合并版的玩家无需再覆盖独立版。

输出目录必须不存在。合并时会校验英文表和社区语言文件，版本不符请勿强行替换。省略 --community-r2 及其参数即可从源码生成独立版。review.csv 是未替换字段清单，包含变量、符号和文件名。已完成静态校验，未逐项实机验证。
