"""异解离线助手。只读输入，绝不提交。Python 3.10+，无第三方依赖。"""
import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

NAMES = dict(zip((35761342,71155456,8540055,34645790,61033809,7428507,33822112,
                  60811211,33700664,96205925,65195679,71197066,67723438,53904087,
                  66403530,93039339,15693423,10045474,8267140,18144506,62015408,
                  47605577,89558743,23002292,35261759,63845230,29301450,46502744),
                 "盖 邪 屠 奈 幽谜 危 七星 灾 领域 福音 审判 蛇 瞬移 拉哈穆 衔尾蛇 提丰 颉颃 泡影 旋风 羽毛扫 浮幽樱 斯奎兹 小世界 重启 强贪 吞食百万 小夜 应战G".split()))
NAMES.update({
    36584821:"红莲",24203749:"大义贼",2729965:"飓风",38625110:"雪中行",
    64664373:"共界",71599345:"决斗者之力",71599346:"决斗者之力",43382198:"昂进",
    66236707:"械刀",42141493:"山雀",23434538:"增殖的G",14558127:"灰流丽",
    94145021:"锁鸟",12067160:"机坏",65741786:"I：P",98127546:"冥神",
    63767246:"No.38",91337277:"充气龙",70843274:"处理机",25958491:"圣翼龙",
    96633955:"承影",58330108:"烈光闪",3233859:"控轮人",68073522:"魂吸收",
})
ZONES = {1:"库",2:"手",4:"怪",8:"魔陷",16:"墓",32:"除外",64:"额外"}
ATTR = dict(zip("盖 邪 屠 奈 幽谜 危 七星 灾".split(),"暗光水炎光地风暗"))
IKAI = set(ATTR) | {"领域","福音","审判"}
SHORT = {v:k for k,v in NAMES.items() if v in IKAI}


def take(pool, keep, add, end=None, cost=None):
    """回收到手的单步校验。只转录 add、合法的 finish 和剩余份数。"""
    opts={}
    counts=Counter()
    for token in add:
        key,sep,name=token.partition("=")
        if not sep or name not in SHORT or not key.isdecimal():
            raise ValueError("格式为 编号=简称，简称用 盖 邪 屠 奈 幽谜 危 七星 灾 领域 福音 审判")
        ref=int(key)
        if ref in opts:
            raise ValueError("候选编号重复")
        opts[ref]=dict(action="add_to_selection",zone=32,owner="self",card_id=SHORT[name])
        counts[name]+=1
    if not counts<=Counter(pool):
        raise ValueError("待加卡数量比剩余池多，先核对当前菜单")
    if end is not None:
        if end<0 or end in opts:
            raise ValueError("检查结束编号")
        opts[end]=dict(action="finish_selection")
    info=reserve(opts,pool,keep,cost or [],end is not None)
    fuel=Counter(ATTR[x] for x in (Counter(pool)-Counter(keep)).elements() if x in ATTR)
    counts={"扣除调度后":dict(fuel),"待付费用":dict(Counter(cost or []))}
    if "建议结束" in info:
        return {"本步只选":info["建议结束"],"动作":"结束选择，预留可满足",**counts}
    if info.get("单独拿取可行"):
        return {"本步可任选一个":info["单独拿取可行"],"动作":"添加一张后，重看新票",**counts}
    return {"暂停核对":info.get("改线","需要调整保留目标或核对结束条件")}


def reserve(options, pool, keep, cost, finish_allowed):
    """扣除预定目标后再分配同属性费用，牌名用本技能简称。"""
    if not set(pool+keep)<=IKAI or not set(cost)<=set(ATTR.values()):
        raise ValueError("请用简称和单字属性，重复资源逐个列出")
    stock=Counter(pool)

    def feasible(remaining):
        if not Counter(keep)<=remaining:
            return False
        fuel=Counter(ATTR[x] for x in (remaining-Counter(keep)).elements() if x in ATTR)
        return Counter(cost)<=fuel

    if not feasible(stock):
        return {"改线":"现有资源无法同时满足调度和费用。"}
    take,protected,unknown,done=[],[],[],[]
    for idx,c in options.items():
        if c["action"]=="finish_selection" and finish_allowed:
            done.append(idx)
        if c["action"]!="add_to_selection":
            continue
        name=NAMES.get(c.get("card_id",c.get("code")))
        own=c.get("owner")=="self" or ("owner" not in c and c.get("controller")==0)
        if (not own or c.get("knowledge")=="unknown" or c.get("zone",c.get("location"))!=32
                or not stock[name]):
            unknown.append(idx)
        elif feasible(stock-Counter([name])):
            take.append(idx)
        else:
            protected.append(idx)
    out={"单独拿取可行":take,"保留":protected,"需核对":unknown}
    if not take and not unknown and len(done)==1:
        out["建议结束"]=done
    return out


def hit(total, lp, take=0, flip=0, atk=0, defense=False, bonus=0, summon=None, deck=None):
    if summon is not None or deck is not None:
        if take or flip or summon not in range(1,9) or deck is None or deck<0:
            raise ValueError("--summon 等级与 --deck 余库一起用，不另传 --take 或 --flip")
        take,flip=1,min(summon,deck)
    if min(total, take, flip, atk, bonus)<0 or take>total or lp<=0:
        raise ValueError("检查总数、离开数量与 LP")
    count=total-take+flip
    power=3000+200*count
    damage=bonus+(0 if defense else max(0,power-atk))
    out=dict(总除外=count,基础攻击=power,预计伤害=damage,还差=max(0,lp-damage),
             前提="不计外部修正、打断和回卷。核对实际面板与攻击资格。")
    if deck is not None:
        out.update(离开里除=take,新里除=flip,剩余主牌=deck-flip)
    return out


def material(bodies, used, called, high):
    """只检查两只下级变拉哈穆，再免解放召唤高星的素材账。"""
    if (len(set(bodies))!=len(bodies) or len(used)!=2 or len(set(used))!=2
            or not set(used)<=set(bodies) or high in bodies or high=="拉哈穆"
            or "拉哈穆" in bodies):
        raise ValueError("给每只下级唯一标签，指定其中两只做素材，再指定手里高星")
    after=[s for s in bodies if s not in used]+["拉哈穆",high]
    if not set(called)<=set(after) or len(called)!=len(set(called)):
        raise ValueError("指定的连接素材已经离场或重复")
    count=len(called)+int("拉哈穆" in called)
    return dict(已用掉=used,免解放后=after,本次素材=called,连接值上限=count,
                可凑四点=count==4 or len(called)==4,
                前提="还需确认通召、免解放与素材合法性，拉哈穆可作 1 或 2")


def line(pool, deck, four=False):
    if deck<0 or not set(pool)<={5,7}:
        raise ValueError("只输入可调用的 5、7 和非负库数")
    have=set(pool)
    if four or not have:
        if deck<8:
            return "库不足八张，不能交蛇。另查合法替代路线。"
        return "先交蛇，结算后重看目标。"+("仅剩极少主牌，先核对回填或斩杀。" if deck<=8+12 else "")
    if have=={5,7}:
        note="目标已齐，留蛇。用福音换盖，保留屠调用另一只。"
        need=5
    else:
        first=next(iter(have))
        need=first
        note=f"先用福音换盖叫{first}星，保留屠。再看里除。"
        if deck-first>=8:
            note+=f"仍缺{12-first}星才考虑在屠③前补蛇。"
        else:
            note+="那时余库不足八张，不能再交蛇。"
    if deck<=12:
        note+="两只登场可能耗尽牌库，先确认回填或收尾。"
    elif len(have)==1 and deck<=20:
        note+="加蛇后可能耗尽牌库，先确认回填或收尾。"
    result=note+f" 双上级都登场时，不交蛇剩{max(0,deck-12)}张。"
    if len(have)==1 and deck-need>=8:
        result+=f"补蛇后完成则剩{max(0,deck-20)}张。"
    return result


def compact(req, pick=None, replay=False, pool=None, keep=None, cost=None):
    if "structuredContent" in req:
        req=req["structuredContent"]
    status=req.get("status")
    if status not in (None,"decision"):
        return {"停止":status}
    if req.get("expires_utc") and not replay:
        end=datetime.fromisoformat(req["expires_utc"].replace("Z","+00:00"))
        if not end.tzinfo or end<=datetime.now(timezone.utc):
            return {"停止":"过期或无时区"}
    view=req.get("view",req)
    typ=view.get("type",view.get("kind"))
    lo=view.get("min",view.get("minimum"))
    hi=view.get("max",view.get("maximum"))
    opts={}
    choices=[]
    for c in view["choices"]:
        ref=c.get("choice_id",c.get("id"))
        if type(ref)!=int or ref in opts:
            raise ValueError("缺少编号或编号重复")
        opts[ref]=c
        code=c.get("card_id",c.get("code"))
        zone=c.get("zone",c.get("location"))
        slot=c.get("field_slot",c.get("slot"))
        owner=c.get("owner")
        if not owner:
            owner={0:"self",1:"opponent"}.get(c.get("controller"))
        ident="?"
        if code and c.get("knowledge")!="unknown" and owner=="self":
            ident=NAMES.get(code) or c.get("card_name") or str(code)
        place={"self":"我","opponent":"对"}.get(owner,"")+ZONES.get(zone,"")
        if slot is not None and slot>=0:
            place+=str(slot)
        row=[ref,c["action"],ident,place]
        flags={k:c[k] for k in ("forced","cancel","ends_selection","tribute_weight",
                               "public_value","components","weight","detail")
               if c.get(k) not in (None,False,[],"")}
        if c.get("public_value")==0:
            flags["public_value"]=0
        choices.append(row+([flags] if flags else []))
    ticket=req.get("ticket")
    rid=ticket.get("request_id") if isinstance(ticket,dict) else req.get("request")
    out=dict(仅复盘=replay,请求=rid,类型=typ,数量=[lo,hi],候选=choices)
    out["约束"]={k:view[k] for k in ("prompt","group_min","group_max","add_count","remove_count",
                   "finish_allowed","cancel_allowed","order_matters","required_total","resources")
               if k in view and view[k] not in (None,"",[])}
    counters={k:req.get("state",req)[k] for k in ("turn","phase","own_turn","deck_left",
              "own_lp","opponent_lp","lp_self","lp_other") if k in req.get("state",req)}
    if counters:
        out["已知"]=counters
    if pool is not None or keep or cost:
        if typ!="unselect" or pool is None:
            raise ValueError("只支持给出剩余资源的回收逐选菜单")
        out["回收检查"]=reserve(opts,pool,keep or [],cost or [],view.get("finish_allowed"))
    if pick is None:
        return out
    if not pick or any(type(i)!=int or i not in opts for i in pick) or len(set(pick))!=len(pick):
        raise ValueError("只用本票候选，不重复编号")
    chosen=[opts[i] for i in pick]
    if "回收检查" in out:
        check=out["回收检查"]
        if any(opts[i]["action"]=="add_to_selection" and i not in check.get("单独拿取可行",[]) for i in pick):
            raise ValueError("此选择会消耗保留牌或身份未明，请核对")
    terminal=[c for c in chosen if c.get("cancel") or c.get("ends_selection")
              or c["action"].startswith(("cancel","finish")) or c["action"]=="pass_chain"]
    if terminal:
        if len(chosen)!=1:
            raise ValueError("结束、取消或放过必须单独选择")
        action=terminal[0]["action"]
        if (action.startswith("finish") and view.get("finish_allowed") is False
            or action.startswith("cancel") and view.get("cancel_allowed") is False
            or action=="pass_chain" and any(c.get("forced") for c in opts.values())):
            raise ValueError("本票不允许此操作")
    elif typ=="unselect":
        if len(pick)!=1:
            raise ValueError("增减选择一次只做一个动作")
    elif not isinstance(lo,int) or not isinstance(hi,int):
        raise ValueError("缺少数量限制")
    elif typ=="tribute":
        weight=sum(c.get("tribute_weight") or c.get("weight") or 0 for c in chosen)
        if weight<lo or len(pick)>hi:
            raise ValueError("解放权重不足或超过张数")
    elif not lo<=len(pick)<=hi:
        raise ValueError("候选数量不符")
    out["仅编号和数量初检"]=pick
    if view.get("required_total") is not None or any(c.get("components") for c in chosen):
        out["另核对"]="分组、总值与素材顺序须按本票另验"
    return out


def match(req, parts, replay=False):
    if "操作" in req and "题" in req:
        rows={int(i):str(v) for i,v in req["操作"].items()}
    else:
        panel=compact(req,replay=replay)
        if "停止" in panel:
            return panel
        rows={i:" ".join([action,name,zone]) for i,action,name,zone,*_ in panel["候选"]}
    allowed={i:name for i,name in rows.items() if all(p in name for p in parts)}
    return {"匹配":allowed,"唯一":len(allowed)==1,"仅复盘":replay or "操作" in req}


def read_deck(path):
    """Read a YDK or a get_deck result without consulting a running client."""
    raw = sys.stdin.buffer.read() if str(path)=="-" else Path(path).read_bytes()
    text = raw.decode("utf-8-sig").strip()
    if text.startswith("{"):
        data = json.loads(text)
        if not isinstance(data,dict):
            raise ValueError("需要 get_deck 的完整结果")
        data = data.get("structuredContent",data)
        if not isinstance(data,dict) or not all(isinstance(data.get(k),list) for k in ("main","extra","side")):
            raise ValueError("需要 main、extra、side，不能用摘要代替")
        groups = [data[k] for k in ("main","extra","side")]
    else:
        groups = []
        for line in text.splitlines():
            item = line.strip()
            if item in ("#main","#extra","!side"):
                if len(groups)>=3 or item!=("#main","#extra","!side")[len(groups)]:
                    raise ValueError("YDK 分区重复或顺序错误")
                groups.append([])
            elif item.isdecimal() and groups:
                groups[-1].append(int(item))
            elif item and not item.startswith("#"):
                raise ValueError("YDK 含未识别的卡号或分区")
    if len(groups)!=3 or not groups[0] or any(type(i)!=int or i<=0 for g in groups for i in g):
        raise ValueError("卡号无效，或缺主卡、额外、副卡分区")
    return groups


def deck(path):
    groups = read_deck(path)
    counts = [Counter(g) for g in groups]
    found = []
    for f in sorted((Path(__file__).resolve().parents[1]/"assets").glob("*.ydk")):
        original = read_deck(f)
        if counts==[Counter(g) for g in original]:
            found.append({"牌表":f.name,"顺序相同":groups==original})
    return {"分区张数":list(map(len,groups)), "各区卡号与份数相同":found,
            "主卡本家数":sum(counts[0][i] for i in SHORT.values()),
            "说明":"按各区精确卡号比对。异画可能不同。无法据此判断洗牌开关、房规或实战强度。"}


def finish(own, other, lp, targets, facedown=None):
    total = own + other
    if min(own,other,*targets)<0 or not targets or lp<=0 or (facedown is not None and not 0<=facedown<=total):
        raise ValueError("请检查除外、攻击力和 LP，双方里除不能多于总除外")
    result = {"双方总除外":total}
    for name,power in (("红莲",400*own),("衔尾蛇",3000+200*total)):
        attacks=[]
        for target in targets:
            damage=max(0,power-target)
            attacks.append(dict(目标攻击=target,预计伤害=damage,还差=max(0,lp-damage)))
        result[name]={"基础攻击":power,"任选其一":attacks}
    if facedown is not None:
        thresholds={10:"战破抗性",20:"取对象破坏",30:"对方结束阶段回收",40:"跳过双方抽牌阶段"}
        result["灾已达门槛"]=[label for limit,label in thresholds.items() if facedown>=limit]
    result["前提"]="只算一次攻击，目标均为可攻击的攻表怪。可直击时用 0。须另查面板、免伤、领域、素材及实际响应。"
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="mode",required=True)
    p=sub.add_parser("deck")
    p.add_argument("path")
    p=sub.add_parser("finish")
    for k in ("own","other","lp"):
        p.add_argument(k,type=int)
    p.add_argument("targets",type=int,nargs="+")
    p.add_argument("--facedown",type=int)
    p=sub.add_parser("hit")
    p.add_argument("total",type=int)
    p.add_argument("lp",type=int)
    for key in ("take","flip","atk","bonus"):
        p.add_argument("--"+key,type=int,default=0)
    p.add_argument("--defense",action="store_true")
    p.add_argument("--summon",type=int)
    p.add_argument("--deck",type=int)
    p=sub.add_parser("material")
    for key in ("bodies","used","called"):
        p.add_argument("--"+key,nargs="+",required=True)
    p.add_argument("--high",required=True)
    p=sub.add_parser("line")
    p.add_argument("--pool",nargs="*",type=int,default=[])
    p.add_argument("--deck",type=int,required=True)
    p.add_argument("--four",action="store_true")
    p=sub.add_parser("take")
    for key in ("pool","keep","add"):
        p.add_argument("--"+key,nargs="+",required=True)
    p.add_argument("--cost",nargs="*")
    p.add_argument("--end",type=int)
    p=sub.add_parser("match")
    p.add_argument("path")
    p.add_argument("parts",nargs="+")
    p.add_argument("--replay",action="store_true")
    p=sub.add_parser("menu")
    p.add_argument("path")
    p.add_argument("--pick",nargs="+",type=int)
    p.add_argument("--replay",action="store_true")
    for key in ("pool","keep","cost"):
        p.add_argument("--"+key,nargs="*")
    args=vars(parser.parse_args())
    mode=args.pop("mode")
    try:
        if mode in ("menu","match"):
            path=args.pop("path")
            raw=sys.stdin.buffer.read() if path=="-" else Path(path).read_bytes()
            fn=compact if mode=="menu" else match
            result=fn(json.loads(raw.decode("utf-8-sig")),**args)
        else:
            result={"line":line,"hit":hit,"material":material,"take":take,
                    "deck":deck,"finish":finish}[mode](**args)
        print(json.dumps(result,ensure_ascii=False,separators=(",",":")))
    except (KeyError,ValueError,TypeError,OSError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
