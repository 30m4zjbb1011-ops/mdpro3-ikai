# MDPro3 异解△ · Codex Skill

用异解△（Ikai / Trirealm）练习起手展开、阻抗时点、后手突破和录像复盘。收录 **9 份 YDK 牌表**、不同对局的决策案例，以及一套只读 Python 工具。

**先试一道题。** 对面剩 6700 LP，场上有 8000 攻的暗流体和 2300 攻的白棋。我方除外 52 张，对方除外 3 张，衔尾蛇该打谁？

衔尾蛇按双方全部除外计数，攻击力是 14000。打暗流体造成 6000，差 700。打白棋造成 **11700**，可以直接结束。若还靠领域封住对方响应，做衔尾蛇时记得留一只五星以上的异解。完整路线见[后手突破与零库算例](references/ikai-60-live.md)。

## 安装与使用

把仓库放在 Codex 的技能目录下，文件夹名为 `mdpro3-ikai`。已有同名技能时先备份。使用默认目录时可以按终端选择一条命令。

**Windows PowerShell**

```powershell
git clone https://github.com/30m4zjbb1011-ops/mdpro3-ikai.git "$HOME\.codex\skills\mdpro3-ikai"
```

**macOS / Linux**

```sh
git clone https://github.com/30m4zjbb1011-ops/mdpro3-ikai.git ~/.codex/skills/mdpro3-ikai
```

也可从 GitHub 下载 ZIP，解压后去掉目录名里的分支后缀，确认入口位于 `~/.codex/skills/mdpro3-ikai/SKILL.md`。自定义了 `CODEX_HOME` 时使用对应的 `skills` 目录。打开新对话，用 `$mdpro3-ikai` 调用。

> 使用 $mdpro3-ikai，按 60 卡共界版分析这手牌。先判断对方最可能在哪一步打断，再给一条受阻后还能继续的路线。

> 使用 $mdpro3-ikai 复盘下面这段连锁。只依据当时公开的信息，指出最晚可以发动增殖的 G 的窗口。

## 从哪里开始

| 想做什么 | 推荐入口 |
| --- | --- |
| 练习 40 卡展开 | [V3 牌表](assets/DBGV_异解△_Lv4针对V3.ydk) · [40 卡打法](references/ikai.md) |
| 练习 60 卡对战 | [共界版](assets/60-共界.ydk) · [昂进版](assets/60-昂进.ydk) · [实战打法](references/ikai-60-live.md) |
| 比较卡位与额外选择 | [牌表索引和共界配对](references/builds.md) · [双决斗者之力候选](assets/60-共界双决斗者之力-候选.ydk) |
| 练习对手意图与阻抗 | [对局窗口](references/matchups.md) · [复盘题](references/review.md) · [早期 60 卡条件路线](references/ikai-60.md) |
| 尝试有趣的组合 | [充气龙一次里除 50 张、念力直击和圣翼龙](references/demos.md) |
| 连接自己的游戏 | [MDPro3 操作与计时](references/play.md) |

## 独立运行只读工具

在仓库根目录运行，需 Python 3.10 或更高版本，仅使用标准库。以下命令依次识别牌表、比较斩杀目标、核对里除区的属性预留。

```sh
python -X utf8 scripts/coach.py deck "assets/60-共界.ydk"
python -X utf8 scripts/coach.py finish 52 3 6700 8000 2300 --facedown 50
python -X utf8 scripts/coach.py take --pool 幽谜 盖 灾 奈 --keep 幽谜 --cost 暗 暗 --add 1=盖 2=灾 3=奈
```

更多用法见[工具说明](references/tools.md)。计算只考虑输入的条件，实际攻守、可用区域、自肃、剩余次数和连锁结果要回到本局核实。

## 范围与限制

- 阅读攻略、分析牌表和使用计算工具无需启动游戏。实战接手需要自行配置兼容的 `mdpro3_live`，并明确授权对应模式、席位和局数。仓库不含客户端、MCP 服务端、卡图、卡片数据库、登录数据或对局录像。
- 记录主要来自 MDPro3 1.4.7 和 1.4.9.2，牌表按测试环境的 2026.7 禁限表核对。使用前请确认所在房间的卡池与规则。部分人机配置有禁止卡或超限投入。
- 普通洗牌实战、指定起手演示和离线条件测试分开记录。双决斗者之力版是候选表，仍需完整对局验证。

## 许可

本项目的原创代码和文档采用 [MIT License](LICENSE)。本项目由玩家独立制作。游戏、卡片名称与相关商标归各自权利人所有。
