# 只读计算与牌表识别

从技能根目录运行 `scripts/coach.py`，使用 Python 3.10 以上和 UTF-8。只读取参数、指定文件和随附资产，不接管游戏。限时中优先按本票操作。下面的例子也可作为离线练习。

## 认表

```text
python -X utf8 scripts/coach.py deck "assets/60-共界.ydk"
python -X utf8 scripts/coach.py deck "assets/60-共界双决斗者之力-候选.ydk"
```

可改为其他 YDK 或完整 get_deck 的 JSON 路径。也可用 `-` 从标准输入读取。按主、额外、副卡分别比对卡号和份数，另外报告顺序。置顶副本与原表可能份数相同、顺序不同。若无匹配，用实际主卡与额外核对版本，检查异画卡号。牌表匹配不证明是否洗牌。

## 斩杀与跳抽

```text
python -X utf8 scripts/coach.py finish 52 3 6700 8000 2300 --facedown 50
python -X utf8 scripts/coach.py finish 26 9 8000 2500 3000
python -X utf8 scripts/coach.py hit 24 8000 --summon 5 --deck 10
```

- `finish` 依次给出己方总除外、对方总除外、对方 LP、可攻击的攻表怪的实攻。若可以直击，目标用 0。可选参数给出双方里除合计。第一例衔尾蛇 14000 攻，两次比较分别差 700 和足够斩杀。第二例红莲 10400 攻，打 2500 还差 100。只比较单次攻差，不断言有召唤资格、可直击或不会被拦。
- `hit` 只算衔尾蛇。第三例从里除调五星，先移出一张再实际里除五张，双方总除外变成 28，攻击 8600。另有代价、无效或攻守变化时按新状态重算。

## 选卡和预留

```text
python -X utf8 scripts/coach.py take --pool 幽谜 盖 灾 奈 --keep 幽谜 --cost 暗 暗 --add 1=盖 2=灾 3=奈
python -X utf8 scripts/coach.py menu "当前请求.json"
python -X utf8 scripts/coach.py menu "已结束的请求.json" --replay
```

第一例要叫幽谜并留两暗，所以列出的三张只可拿奈。每增减一次就以新菜单重新计算。`menu` 仅校验当前候选与部分数量约束，不提供完整场面或保护判定。复盘模式允许读过期样例，不能将其用作新票。工具没有发送操作、抓取对局或读取隐藏信息的能力。原有 `line` 和 `material` 是特定起手的假设计算，不能替代本局的真实材料与自肃检查。
