# -*- coding: utf-8 -*-
"""
《行业智能化总结1.0》可编辑版构建脚本（原生形状 + 文本框，可在 PowerPoint/WPS 直接编辑）。
与整页图版 output/行业智能化总结1.0.pptx 内容同源；坐标按 source/slide-0N.html 的 1920x1080 布局转录。
用法：python3 build_editable.py
依赖：ppt_kit（仓库根目录）、python-pptx
"""
import sys
sys.path.insert(0, "/Users/apple/SocratesAI")
from ppt_kit import slide, rect, txt, R, oval
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

FONT = "PingFang SC"

# ---- 暗色调色板（与 source/*.html DARK_THEME_OVERRIDE 一致）----
BG     = RGBColor(0x07, 0x08, 0x09)
PANEL  = RGBColor(0x0B, 0x0D, 0x0F)
PANEL2 = RGBColor(0x0D, 0x0F, 0x11)
CARD   = RGBColor(0x11, 0x13, 0x15)
CARDH  = RGBColor(0x15, 0x17, 0x19)
CHIP   = RGBColor(0x1A, 0x1D, 0x20)
CHIPD  = RGBColor(0x26, 0x29, 0x2D)
BORD   = RGBColor(0x34, 0x37, 0x3B)
BORD2  = RGBColor(0x35, 0x39, 0x3D)
BORD3  = RGBColor(0x3B, 0x3F, 0x44)
DIVID  = RGBColor(0x2B, 0x2E, 0x32)
RED    = RGBColor(0xC7, 0x00, 0x0B)
REDD   = RGBColor(0xAF, 0x00, 0x0A)
REDTX  = RGBColor(0xFF, 0x6B, 0x75)
REDTX2 = RGBColor(0xFF, 0x90, 0x97)
REDTX3 = RGBColor(0xFF, 0xD8, 0xDB)
REDBG  = RGBColor(0x1C, 0x11, 0x13)
REDBG2 = RGBColor(0x26, 0x14, 0x16)
REDBRD = RGBColor(0x71, 0x30, 0x39)
REDBGH = RGBColor(0x1B, 0x10, 0x12)
REDBGH2= RGBColor(0x17, 0x10, 0x12)
REDLN  = RGBColor(0xC6, 0x4B, 0x53)
GRN    = RGBColor(0x2D, 0x7B, 0x5B)
GRNTX  = RGBColor(0x78, 0xD7, 0xA6)
GRNBG  = RGBColor(0x0F, 0x17, 0x14)
GRNCD  = RGBColor(0x13, 0x20, 0x1B)
GRNBD  = RGBColor(0x29, 0x48, 0x3B)
W      = RGBColor(0xFF, 0xFF, 0xFF)
SUB    = RGBColor(0xB9, 0xBD, 0xC2)
MUT    = RGBColor(0xAE, 0xB2, 0xB7)
BODY   = RGBColor(0xD0, 0xD3, 0xD6)
BODY2  = RGBColor(0xF2, 0xF3, 0xF4)
FAINT  = RGBColor(0x8B, 0x90, 0x96)
DIM    = RGBColor(0x7A, 0x7F, 0x85)
GREY   = RGBColor(0x5A, 0x5E, 0x64)
GREY2  = RGBColor(0x50, 0x54, 0x5A)

PXW, PXH = 1920.0, 1080.0
_K = 13.333 / PXW

def X(px): return Inches(px * _K)

def cw(n, pt):
    """苹方字宽估算：CJK ≈ 1.34pt/字，ASCII ≈ 0.78pt/字，返回 px"""
    px = 0.0
    for ch in n:
        px += pt * (1.34 if ord(ch) > 0x2E80 else 0.78)
    return px

def _fnt(r, pt, color, bold):
    r.font.size = Pt(pt); r.font.color.rgb = color; r.font.bold = bold
    r.font.name = FONT
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {}); rPr.append(ea)
    ea.set('typeface', FONT)

def tx(s, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
       ls=1.15, sa=0, wrap=True):
    """paras: [[(text, pt, color, bold), ...], ...]；坐标与字号均为 px/pt 换算后"""
    tb = txt(s, X(x), X(y), X(w), X(h),
             [[R(t, pt, c, b) for (t, pt, c, b) in para] for para in paras],
             align=align, anchor=anchor, space_after=sa, line_spacing=ls, wrap=wrap)
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            _fnt(r, r.font.size.pt, r.font.color.rgb, r.font.bold)
    return tb

def box(s, x, y, w, h, fill, line=None, lw=1.0, rnd=True):
    return rect(s, X(x), X(y), X(w), X(h), fill, line=line, line_w=lw, round_=rnd)

def chipbx(s, x, y, w, h, text, fill, line, tc, pt, bold=True, lw=1.0, ls=1.0):
    box(s, x, y, w, h, fill, line=line, lw=lw)
    tx(s, x + 4, y, w - 8, h, [[(text, pt, tc, bold)]],
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, ls=ls, wrap=False)

def hline(s, x, y, w, color=DIVID, th=1.2):
    rect(s, X(x), X(y), X(w), Pt(th), color)

def vline(s, x, y, h, color=BORD, th=1.2):
    rect(s, X(x), X(y), Pt(th), X(h), color)

def dark_slide(prs, title, subtitle, tag, big=False):
    s = slide(prs)
    rect(s, 0, 0, Inches(13.333), Inches(7.5), BG)
    box(s, 70, 30, 1780, 4, RED, rnd=False)
    hy = 165
    tx(s, 70, 46, 1780, 44, [[(title, 25, W, True)]], ls=1.1, wrap=False)
    tx(s, 70, 104, 1400, 26, [[(subtitle, 12.5, SUB, False)]], wrap=False)
    tw = int(cw(tag, 12.75)) + 44
    chipbx(s, 1850 - tw, 96, tw, 42, tag, REDBGH, REDBRD, REDTX2, 12.75, lw=1.0)
    hline(s, 70, hy, 1780)
    return s

def verdict(s, runs_label, runs_body, bnd_head, bnd_text, source):
    hline(s, 70, 964, 1780)
    box(s, 70, 974, 1190, 70, REDBG)
    rect(s, X(70), X(974), X(6), X(70), RED, round_=False)
    tx(s, 96, 974, 1156, 70, [[(runs_label, 15, REDTX, True)] + runs_body],
       anchor=MSO_ANCHOR.MIDDLE, ls=1.2)
    tx(s, 1290, 970, 560, 82,
       [[(bnd_head, 10.5, RGBColor(0xE3, 0xE5, 0xE7), True), (bnd_text, 10.5, MUT, False)],
        [(source, 7.5, RGBColor(0x8B, 0x8F, 0x94), False)]],
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.TOP, ls=1.3, sa=4)

def arrow(s, x, y, w, h, ch="→", pt=22.5, color=REDTX):
    tx(s, x, y, w, h, [[(ch, pt, color, True)]],
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)

# ============================================================ 第1页 ROI
def s1(prs):
    s = dark_slide(prs,
        "只有跨过 ROI 阈值，行业智能化才能形成商业闭环并走向规模化产业发展",
        "价值可度量、收益可兑现、成本可覆盖，才能形成持续投入与产业扩散的正循环",
        "洞察分析｜经济性原理", big=True)
    # 商业闭环公式
    box(s, 70, 183, 1780, 342, PANEL2, line=BORD)
    tx(s, 90, 199, 300, 27, [[("商业闭环公式", 13.5, RGBColor(0xC8, 0xCB, 0xD0), True)]])
    chipbx(s, 1560, 197, 270, 38, "不能只计算 Token / 算力成本", RGBColor(0x24, 0x13, 0x15), REDBRD, RGBColor(0xFF, 0x8A, 0x92), 11.25)
    EY, EH = 241, 266
    # 总价值
    box(s, 90, EY, 820, EH, GRNBG, line=BORD2)
    rect(s, X(90), X(EY), X(820), X(6), GRN, round_=False)
    tx(s, 108, EY + 14, 110, 32, [[("总价值", 19.5, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    chipbx(s, 222, EY + 16, 252, 28, "可衡量 · 可归因 · 可持续", RGBColor(0x16, 0x31, 0x26), GRNBD, GRNTX, 11.25)
    v = [("↗", "效率提升价值", "用更少的人、时间和资源，取得更高质量的业务结果。", "人效↑　周期↓　质量↑　损耗↓"),
         ("✦", "新创造价值", "形成原来做不到的新产品、新服务、新收入与新体验。", "增量收入　新业务　风险降低")]
    vx = [108, 514]
    for i, (ic, name, p, ex) in enumerate(v):
        mx = vx[i]
        box(s, mx, 304, 360, 183, GRNCD, line=GRNBD)
        box(s, mx + 16, 318, 28, 28, RGBColor(0x1F, 0x3A, 0x2E))
        tx(s, mx + 16, 318, 28, 28, [[(ic, 13, GRNTX, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, mx + 52, 318, 290, 28, [[(name, 16.5, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, mx + 16, 358, 330, 70, [[(p, 12.5, RGBColor(0xD4, 0xD7, 0xDA), False)]], ls=1.3)
        tx(s, mx + 16, 454, 330, 26, [[(ex, 12, GRNTX, True)]], wrap=False)
    tx(s, 468, 304, 46, 183, [[("+", 28, MUT, False)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    tx(s, 919, EY, 78, EH, [[(">", 60, RED, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    # 全生命周期成本
    box(s, 1006, EY, 820, EH, CARD, line=BORD2)
    rect(s, X(1006), X(EY), X(820), X(6), RGBColor(0x85, 0x85, 0x85), round_=False)
    tx(s, 1024, EY + 14, 230, 32, [[("全生命周期成本", 19.5, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    chipbx(s, 1284, EY + 16, 188, 28, "建设 + 运行 + 变革", CHIPD, BORD3, RGBColor(0xD9, 0xDC, 0xE0), 11.25)
    c = [("M", "模型成本", "训练、调用、推理与持续优化。", "选型 · 调优 · 评测", 1021, 215),
         ("D", "部署成本", "数据集成、安全治理与运维。", "集成 · 治理 · 运维", 1281, 215),
         ("O", "组织变革成本", "流程、岗位、能力与权责重构。", "流程 · 人员 · 权责 · 文化", 1541, 269)]
    for i, (ic, name, p, ex, mx, mw) in enumerate(c):
        box(s, mx, 308, mw, 183, RGBColor(0x19, 0x1B, 0x1E), line=BORD2)
        box(s, mx + 14, 318, 24, 24, RGBColor(0x2A, 0x2D, 0x31))
        tx(s, mx + 14, 318, 24, 24, [[(ic, 11, RGBColor(0xF0, 0xF1, 0xF2), True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, mx + 44, 317, mw - 56, 26, [[(name, 14.5, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, mx + 14, 354, mw - 28, 90, [[(p, 10, BODY, False)]], ls=1.35)
        tx(s, mx + 14, 456, mw - 28, 30, [[(ex, 10.5, RGBColor(0xBF, 0xC3, 0xC7), False)]], ls=1.15)
    for px_ in (1193, 1431):
        tx(s, px_, 304, 31, 183, [[("+", 22, MUT, False)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    # 历史类比
    tx(s, 70, 545, 720, 34, [[("通用技术只有跨过 ROI 阈值，才会从局部试点扩散为产业基础", 18.75, W, True)]], wrap=False)
    hline(s, 800, 561, 870, RGBColor(0x35, 0x38, 0x3C))
    tx(s, 1680, 547, 150, 28, [[("历史类比｜定性机制", 12, MUT, False)]], align=PP_ALIGN.RIGHT, wrap=False)
    h = [("蒸", "蒸汽机", "机械化", "替代人畜力，提升连续生产与运输能力", "设备、燃料、厂房与流程改造", "关键行业率先跨过阈值 → 机械化扩散"),
         ("电", "电力", "电气化", "标准化供能，重构生产布局与设备效率", "电网、用电设备与生产组织改造", "系统价值覆盖基础设施投入 → 电气化规模化"),
         ("网", "互联网", "网络化", "降低连接和协同成本，创造新商业模式", "网络、信息系统与业务流程重构", "连接价值超过转型成本 → 网络效应形成")]
    hx = [70, 669, 1268]
    for i, (ic, name, era, m1, m2, th) in enumerate(h):
        x = hx[i]; hw = 581 if i < 2 else 582
        box(s, x, 594, hw, 272, CARD, line=BORD2)
        rect(s, X(x), X(594), X(6), X(272), RED, round_=False)
        oval(s, X(x + 17), X(612), X(88), RGBColor(0x1A, 0x1C, 0x1F), line=RGBColor(0x3B, 0x3E, 0x42), line_w=1.0)
        tx(s, x + 17, 612, 88, 88, [[(ic, 22, RGBColor(0xE7, 0xE9, 0xEB), True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, x + 121, 610, 440, 34, [[(name, 20, W, True), ("　" + era, 11.25, MUT, False)]], wrap=False)
        tx(s, x + 121, 656, 70, 22, [[("价值机制", 11.5, RGBColor(0xE0, 0x52, 0x58), True)]], wrap=False)
        tx(s, x + 215, 656, 348, 40, [[(m1, 11, RGBColor(0xD1, 0xD4, 0xD7), False)]], ls=1.2)
        tx(s, x + 121, 690, 76, 22, [[("覆盖成本", 12.75, RGBColor(0xE0, 0x52, 0x58), True)]], wrap=False)
        tx(s, x + 215, 690, 346, 40, [[(m2, 12.75, RGBColor(0xD1, 0xD4, 0xD7), False)]], ls=1.2)
        box(s, x + 17, 814, hw - 34, 44, RGBColor(0x19, 0x1B, 0x1E), line=RGBColor(0x35, 0x38, 0x3C), rnd=False)
        tx(s, x + 17, 814, hw - 34, 44, [[(th, 12.75, BODY2, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    box(s, 70, 880, 1780, 57, RGBColor(0x1D, 0x11, 0x13), line=RGBColor(0x6C, 0x2A, 0x31))
    tx(s, 90, 880, 1740, 57,
       [[("共同机制：", 15.75, RGBColor(0xF5, 0xF6, 0xF7), True), ("关键场景跨过 ROI 阈值", 15.75, REDTX, True),
         (" → 从试点走向规模复制 → 形成产业正循环", 15.75, RGBColor(0xF5, 0xF6, 0xF7), True)]],
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    verdict(s, "ROI 不是一次性验收指标，而是",
           [("产业正循环的起点", 15.5, REDTX, True), ("：价值覆盖成本 → 收益兑现 → 再投入 → 规模复制。", 15.5, W, True)],
           "适用边界：", "按具体场景和完整生命周期测算，纳入风险治理、人员爬坡及流程重构；历史案例用于说明共同机制。",
           "口径详见 planning/slide-plan.md 与 research/slide-01（用户观点 U-01）")

# ============================================================ 第2页 分梯队
def s2(prs):
    s = dark_slide(prs,
        "行业智能化不是信息化、数字化的线性延伸，而是由产业成熟度决定的分梯队演进",
        "数字基础只是起点；数据闭环、行业知识、执行权限、风险治理与组织重构，共同决定发展路径和节奏",
        "洞察分析｜产业成熟度")
    # 演进带
    box(s, 70, 181, 1780, 160, PANEL2, line=BORD)
    st = [("01", "信息化", "业务搬进系统，实现流程上线与基本规范。", "流程在线｜系统分立｜人主导执行", 90, False),
          ("02", "数字化", "数据贯通、可视运营：机器分析、人做决策。", "数据连接｜经营分析｜人主导决策", 624, False)]
    for num, name, p, lg, x, _smart in st:
        box(s, x, 194, 457, 130, CARD, line=BORD2)
        tx(s, x + 397, 200, 44, 30, [[(num, 22.5, GREY2, True)]], align=PP_ALIGN.RIGHT, wrap=False)
        tx(s, x + 17, 204, 240, 32, [[(name, 17.5, W, True)]], wrap=False)
        tx(s, x + 17, 246, 423, 48, [[(p, 10.5, RGBColor(0xD1, 0xD4, 0xD7), False)]], ls=1.25)
        tx(s, x + 17, 302, 423, 24, [[(lg, 10.5, MUT, False)]], wrap=False)
    arrow(s, 547, 244, 66, 40, pt=28, color=MUT)
    # 非线性跃迁
    box(s, 1092, 194, 270, 130, REDBGH, line=REDBRD)
    chipbx(s, 1127, 202, 200, 28, "非线性跃迁", RED, RED, W, 11.25)
    brk = ["行业知识资产化", "模型接入工具", "权限与责任", "持续评测运营"]
    for i, b in enumerate(brk):
        bx = 1104 + (i % 2) * 126; by = 240 + (i // 2) * 40
        chipbx(s, bx, by, 119, 33, b, RGBColor(0x24, 0x14, 0x16), REDBRD, REDTX3, 10.5)
    box(s, 1373, 194, 457, 130, REDBGH2, line=REDBRD)
    rect(s, X(1373), X(194), X(457), X(5), RED, round_=False)
    tx(s, 1390, 200, 44, 30, [[("03", 22.5, GREY2, True)]], align=PP_ALIGN.RIGHT, wrap=False)
    tx(s, 1390, 204, 300, 32, [[("智能化", 18.75, W, True)]], wrap=False)
    tx(s, 1390, 242, 423, 44, [[("AI进入业务决策与任务执行，重构生产决策机制。", 10, RGBColor(0xD1, 0xD4, 0xD7), False)]], ls=1.25)
    loop = ["感知", "认知", "决策", "执行", "反馈"]
    lx = 1390
    for i, lp in enumerate(loop):
        chipbx(s, lx, 300, 60, 26, lp, RGBColor(0x29, 0x14, 0x16), REDBRD, RGBColor(0xFF, 0x92, 0x99), 10.5)
        lx += 60
        if i < 4:
            tx(s, lx, 300, 18, 26, [[("→", 10.5, REDTX, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
            lx += 18
    # 六层->四梯队主面板
    box(s, 70, 355, 1780, 605, PANEL, line=BORD)
    box(s, 70, 355, 1780, 46, CARDH, line=BORD, rnd=False)
    tx(s, 86, 355, 400, 46, [[("四梯队演进地图", 15, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    tx(s, 1200, 355, 634, 46, [[("产业基础不同，路径、节奏和落地形态也不同", 9.75, MUT, False)]],
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    # 成熟度轴（竖排文字）
    rect(s, X(97), X(428), X(2), X(505), RGBColor(0x77, 0x7C, 0x82), round_=False)
    tx(s, 84, 408, 28, 18, [[("▲", 9, RGBColor(0x77, 0x7C, 0x82), True)]], align=PP_ALIGN.CENTER, wrap=False)
    tx(s, 84, 560, 28, 240, [[(ch, 11, SUB, True)] for ch in "当前智能化成熟度提升"],
       align=PP_ALIGN.CENTER, ls=1.0, sa=0)
    tiers = [
        dict(y=408, hh=118, bar=RGBColor(0xA9, 0x00, 0x0A), ic="网", t="T1", sub="互联网",
             sig=[("数字原生", 0), ("实时闭环", 0), ("产品级快速迭代", 1)], lbl="发展路径",
             flow=["推荐/搜索", "内容生成", "智能体", "业务自优化"], assets=None, proof="stats"),
        dict(y=536, hh=128, bar=REDLN, ic="盾", t="T2", sub="金融 / 电信",
             sig=[("高数字化", 0), ("强监管", 0), ("高可靠 · 先可控", 1)], lbl="发展路径",
             flow=["辅助决策", "可审计", "人机协同", "受控自动"], assets=None, proof="t2"),
        dict(y=674, hh=150, bar=RGBColor(0xE1, 0x8B, 0x90), ic="厂", t="T3", sub="实体产业\n与公共服务",
             sig=[("物理世界", 0), ("多主体", 0), ("未来增量潜力最大", 1)], lbl="强场景沉淀行业资产",
             flow=["强场景", "物理—数据闭环", "行业资产", "规模复制"],
             assets=["知识/SOP", "模板Skill", "业务规则", "评测案例"], proof="t3"),
        dict(y=834, hh=116, bar=RGBColor(0xAF, 0xAF, 0xAF), ic="叶", t="T4", sub="农业等",
             sig=[("底座不均", 0), ("主体分散", 0), ("先补底座 · 滚动复制", 1)], lbl="发展路径",
             flow=["感知/装备", "标准数据", "辅助决策", "自动执行"], assets=None, proof="t4"),
    ]
    FX = 146
    for t in tiers:
        y, hh = t["y"], t["hh"]
        box(s, FX, y, 1692, hh, CARD, line=BORD2)
        rect(s, X(FX), X(y), X(7), X(hh), t["bar"], round_=False)
        oval(s, X(FX + 18), X(y + (hh - 54) / 2), X(54), REDBG2 if t["t"] != "T4" else RGBColor(0x20, 0x23, 0x26),
             line=REDBRD if t["t"] != "T4" else RGBColor(0x49, 0x4D, 0x52), line_w=1.0)
        tx(s, FX + 18, y + (hh - 54) / 2, 54, 54, [[(t["ic"], 16, REDTX if t["t"] != "T4" else RGBColor(0xD5, 0xD8, 0xDB), True)]],
           align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        sub_lines = [[(t["t"], 21, W, True)]] + [[(ln, 12, RGBColor(0xC8, 0xCB, 0xD0), True)] for ln in t["sub"].split("\n")]
        tx(s, FX + 84, y + (hh - 30 - 24 * len(sub_lines)) / 2, 130, 24 * len(sub_lines) + 32, sub_lines, ls=1.15)
        vline(s, FX + 145, y + 8, hh - 16)
        # 信号标签
        sx = FX + 153
        c1, c2, key = t["sig"]
        cy = y + (hh - 96) / 2
        chipbx(s, sx, cy, 110, 40, c1[0], CHIP, BORD3, BODY2, 12)
        chipbx(s, sx + 120, cy, 110, 40, c2[0], CHIP, BORD3, BODY2, 12)
        chipbx(s, sx, cy + 48, 230, 40, key[0], REDBG2, REDBRD, REDTX2, 12)
        vline(s, FX + 400, y + 8, hh - 16)
        # 发展路径
        tx(s, FX + 413, y + 10, 240, 20, [[(t["lbl"], 10.5, MUT, False)]], wrap=False)
        nw = [int(cw(n, 12)) + 28 for n in t["flow"]]
        total = sum(nw) + 3 * 18
        nx = FX + 400 + 13 + (494 - total) / 2
        ny = y + (hh - 38) / 2 - (10 if t["assets"] else 0)
        for i, n in enumerate(t["flow"]):
            chipbx(s, nx, ny, nw[i], 38, n, CHIP, BORD3, W, 12)
            nx += nw[i]
            if i < 3:
                tx(s, nx, ny, 18, 38, [[("→", 14, RED, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
                nx += 18
        if t["assets"]:
            aw = [max(len(a) * 11 + 22, 84) for a in t["assets"]]
            ax = FX + 400 + 13 + (494 - sum(aw) - 3 * 7) / 2
            for i, a in enumerate(t["assets"]):
                chipbx(s, ax, ny + 46, aw[i], 28, a, REDBG2, REDBRD, RGBColor(0xFF, 0x9A, 0xA1), 10.5)
                ax += aw[i] + 7
        vline(s, FX + 920, y + 8, hh - 16)
        px_ = FX + 933; pw = 1692 - 933 - 13
        if t["proof"] == "stats":
            stats = [("400万", " 商家"), ("1亿+", " 营销素材"), ("20亿", " 商品理解")]
            sw = (pw - 16) / 3
            for i, (n, l) in enumerate(stats):
                bx = px_ + i * (sw + 8)
                box(s, bx, y + (hh - 40) / 2, sw, 40, RGBColor(0x19, 0x1B, 0x1E), line=RGBColor(0x3A, 0x3D, 0x41))
                tx(s, bx, y + (hh - 40) / 2, sw, 40, [[(n, 16.5, RGBColor(0xFF, 0x55, 0x60), True), (l, 11.25, RGBColor(0xC6, 0xC9, 0xCD), False)]],
                   align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        elif t["proof"] == "t2":
            pc = [("金融｜普惠信贷", [("RAG + 行业知识库", 11.25, BODY, False)]),
                  ("电信｜故障诊断", [("自动化率 ", 11.25, BODY, False), ("60%→90%", 14, RGBColor(0xFF, 0x55, 0x60), True)])]
            for i, (b, rest) in enumerate(pc):
                bx = px_ + i * (pw / 2 + 4)
                box(s, bx, y + (hh - 62) / 2, pw / 2 - 8, 62, RGBColor(0x19, 0x1B, 0x1E), line=RGBColor(0x3A, 0x3D, 0x41))
                rect(s, X(bx), X(y + (hh - 62) / 2), X(4), X(62), RGBColor(0xD8, 0x79, 0x7F), round_=False)
                tx(s, bx + 12, y + (hh - 62) / 2 + 6, pw / 2 - 30, 24, [[(b, 12.75, W, True)]], wrap=False)
                tx(s, bx + 12, y + (hh - 62) / 2 + 32, pw / 2 - 30, 24, [rest], wrap=False)
        elif t["proof"] == "t3":
            sec = [("电", "电力", "隐患识别95%"), ("城", "城市", "路桥隧管养"), ("交", "交通", "拥堵预测"),
                   ("工", "工业", "小时→分钟"), ("医", "医疗", "准确率97%"), ("教", "教育", "效率+30%")]
            sw = (pw - 14) / 3
            for i, (ic, b, sp_) in enumerate(sec):
                bx = px_ + (i % 3) * (sw + 8); by = y + 9 + (i // 3) * 72
                box(s, bx, by, sw, 62, RGBColor(0x19, 0x1B, 0x1E), line=RGBColor(0x3A, 0x3D, 0x41))
                oval(s, X(bx + 10), X(by + 14), X(34), RGBColor(0x2A, 0x15, 0x17), line_w=0)
                tx(s, bx + 10, by + 14, 34, 34, [[(ic, 12, RGBColor(0xFF, 0x8D, 0x94), True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
                tx(s, bx + 52, by + 8, sw - 60, 24, [[(b, 11.25, RGBColor(0xFF, 0x91, 0x98), True)]], wrap=False)
                tx(s, bx + 52, by + 32, sw - 60, 22, [[(sp_, 10.5, BODY2, False)]], wrap=False)
        else:
            tx(s, px_, y + 8, 400, 24, [[("水稻全程智慧种植", 12.75, W, True)]], wrap=False)
            ag = [("13", "环节"), ("49", "决策点"), ("10", "算法"), ("23", "模型")]
            aw = (pw - 21) / 4
            for i, (n, l) in enumerate(ag):
                bx = px_ + i * (aw + 7)
                box(s, bx, y + 36, aw, 62, RGBColor(0x19, 0x1B, 0x1E), line=RGBColor(0x3A, 0x3D, 0x41))
                tx(s, bx, y + 41, aw, 32, [[(n, 15, RGBColor(0xFF, 0x55, 0x60), True)]], align=PP_ALIGN.CENTER, wrap=False)
                tx(s, bx, y + 76, aw, 18, [[(l, 9.75, RGBColor(0xC6, 0xC9, 0xCD), False)]], align=PP_ALIGN.CENTER, wrap=False)
    verdict(s, "项目判断：",
           [("短期成熟度看 T1/T2，未来增量潜力看 T3；产业智能化不会齐步走，而是按行业基础跨越不同台阶。", 15, W, True)],
           "边界说明：", "四梯队反映当前成熟度与典型路径，不构成行业价值排序；行业内部差异可能大于行业间差异。",
           "来源详见 research/slide-02-evidence.md")

# ============================================================ 第3页 分工协同
def s3(prs):
    s = dark_slide(prs,
        "行业智能化不是交付一个固定产品，产业分工与协同必须从项目制走向持续运营",
        "“客户提需求、集成商接单、演示验收、结项走人”的项目制，无法承载需要持续喂养、持续评估、持续使用与优化的智能化系统",
        "洞察分析｜产业协同")
    # 现状带
    box(s, 70, 179, 1780, 186, PANEL2, line=BORD)
    tx(s, 88, 191, 420, 26, [[("传统项目制交付（现状）", 14.25, W, True)]], wrap=False)
    tx(s, 1400, 193, 432, 24, [[("一次性交付视角 · 结项即关系终点", 10.5, MUT, False)]], align=PP_ALIGN.RIGHT, wrap=False)
    chain = [("客户提需求", 0), ("集成商接单", 0), ("交付“能演示”的系统", 0), ("验收", 0), ("结项 · 走人", 1)]
    cx = 88
    for i, (n, end) in enumerate(chain):
        wd = int(cw(n, 13.5)) + 32
        f, l, tc = (REDBG2, REDBRD, REDTX2) if end else (CHIP, BORD3, BODY2)
        lw_ = 1.6 if end else 1.0
        box(s, cx, 228, wd, 56, f, line=l, lw=lw_)
        tx(s, cx + 6, 228, wd - 12, 56, [[(n, 13.5, tc, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        cx += wd
        if i < 4:
            arrow(s, cx, 228, 30, 56, pt=20, color=MUT); cx += 30
    box(s, 1568, 231, 244, 50, None, line=GREY, lw=1.2)
    tx(s, 1574, 231, 232, 50, [[("交付物：验收后即静止的系统", 10.5, MUT, False)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    box(s, 88, 300, 1724, 50, REDBG, line=REDBRD)
    tx(s, 108, 300, 1684, 50, [[("验收即终点：", 11.5, REDTX2, True),
        ("喂养停止 · 评估停止 · 业务使用与优化停止 —— 系统静止，价值随业务变化衰减", 11.5, REDTX3, False)]],
       anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    # 目标模式
    box(s, 70, 377, 1780, 540, PANEL, line=BORD)
    box(s, 70, 377, 1780, 46, CARDH, line=BORD, rnd=False)
    tx(s, 86, 377, 420, 46, [[("持续运营协同（目标模式）", 15, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    tx(s, 1150, 377, 684, 46, [[("围绕“三个持续”重组产业分工 · 项目推导的典型形态", 9.75, MUT, False)]],
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    vline(s, 1280, 423, 492)
    # 闭环（左）
    lc = [
        (84, 437, "1", "持续喂养", "FEED", "数据、知识与样本", "回流注入", "；评测集随业务扩容。", "来源：", "业务数据回流 · 标注样本 · 知识更新", CARD, BORD2),
        (712, 437, "2", "持续使用", "USE", "嵌入业务流程与生产系统；", "真实使用", "产生反馈。", "场所：", "业务系统 · 生产流程 · 用户触点", CARD, BORD2),
        (712, 721, "3", "持续评估", "EVALUATE", "效果、成本与风险", "持续评测", "；指标回归业务。", "形式：", "评测集回归 · 线上指标 · 成本与风险监测", CARD, BORD2),
        (84, 721, "4", "持续优化", "OPTIMIZE", "模型、知识、规则与流程迭代；", "成果反哺业务", "并回流。", "对象：", "模型 · 知识 · 业务规则 · 流程", REDBGH2, REDBRD),
    ]
    for x, y, idx, name, en, pre, em, post, nl, nv, f, l in lc:
        box(s, x, y, 564, 180, f, line=l)
        box(s, x + 16, y + 14, 26, 26, REDD, rnd=False)
        tx(s, x + 16, y + 14, 26, 26, [[(idx, 10.5, W, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, x + 52, y + 13, 240, 28, [[(name, 15.75, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, x + 420, y + 16, 126, 22, [[(en, 9, DIM, True)]], align=PP_ALIGN.RIGHT, wrap=False)
        tx(s, x + 16, y + 52, 532, 32, [[(pre, 11.25, BODY, False), (em, 11.25, REDTX, True), (post, 11.25, BODY, False)]], ls=1.25)
        hline(s, x + 16, y + 114, 532, RGBColor(0x3A, 0x3D, 0x41))
        tx(s, x + 16, y + 124, 532, 24, [[(nl, 10, SUB, True), (nv, 10, FAINT, False)]], wrap=False)
    arrow(s, 654, 505, 48, 44, pt=22.5)
    arrow(s, 654, 789, 48, 44, ch="←", pt=22.5)
    tx(s, 84, 648, 34, 42, [[("↑", 22.5, REDTX, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    tx(s, 1258, 648, 34, 42, [[("↓", 22.5, REDTX, True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    box(s, 124, 627, 1112, 84, REDBGH, line=REDBRD)
    tx(s, 140, 627, 1080, 84,
       [[("三个持续", 16.5, REDTX2, True), ("　喂养 · 评估 · 使用与优化　", 11.25, RGBColor(0xFF, 0xB9, 0xBE), True),
         ("智能化系统是持续演进的运营对象，不是一次性交付物", 10.5, RGBColor(0xC8, 0xCB, 0xD0), False)]],
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    # 角色（右）
    tx(s, 1295, 437, 300, 22, [[("协同角色与分工", 11.25, RGBColor(0xC8, 0xCB, 0xD0), True)]], wrap=False)
    tx(s, 1460, 438, 390, 20, [[("典型形态 · 按行业与合同结构调整", 9.75, FAINT, False)]], align=PP_ALIGN.RIGHT, wrap=False)
    roles = [("业主 / 业务方", "选择场景、供给业务规则，把系统", "嵌入流程", "并反馈使用。"),
             ("模型与平台方", "提供模型、Agent 平台与数据基座，", "持续升级能力", "。"),
             ("集成商 / 服务方", "从一次性集成转向部署、代运维与", "长期服务", "。"),
             ("运营团队 · 共建", "数据喂养、评测维护、知识沉淀——", "系统的“饲养员”", "。")]
    for i, (name, pre, em, post) in enumerate(roles):
        y = 465 + i * 98
        box(s, 1295, y, 555, 88, RGBColor(0x16, 0x18, 0x1B), line=RGBColor(0x3A, 0x3D, 0x41))
        rect(s, X(1295), X(y), X(5), X(88), REDLN, round_=False)
        tx(s, 1312, y + 9, 400, 24, [[(name, 13, W, True)]], wrap=False)
        tx(s, 1312, y + 38, 524, 44, [[(pre, 10, RGBColor(0xD0, 0xD3, 0xD6), False), (em, 10, RGBColor(0xFF, 0x9A, 0xA1), True), (post, 10, RGBColor(0xD0, 0xD3, 0xD6), False)]], ls=1.2)
    box(s, 1295, 859, 555, 44, REDBGH, line=REDBRD, lw=1.6)
    tx(s, 1305, 859, 535, 44, [[("安全与治理（贯穿）：", 10, REDTX2, True), ("数据权限 · 效果审计 · 责任归属持续监督", 10, REDTX3, False)]],
       align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    verdict(s, "项目判断：",
           [("验收不是终点而是运营起点——从“结项走人”走向持续喂养、评估与使用优化，智能化才能形成价值正循环。", 15, W, True)],
           "边界说明：", "新旧分工对比为项目推导的典型形态，不代表所有项目；责任划分、商务与考核机制需按行业与合同结构具体设计。",
           "来源：U-02 用户观点 + 项目推导，详见 research/slide-03-evidence.md")

# ============================================================ 第4页 知识沉淀
def s4(prs):
    s = dark_slide(prs,
        "行业知识沉淀要走三步：结构化入库、逐条溯源校验、业务测试题持续验证",
        "关键知识与 know-how 散落在文档、图纸和个人经验中；建议以“结构化 → 溯源校验 → 业务评测”三步，把行业知识存进可验证、可运营的知识库",
        "洞察分析｜行业资产")
    # 现状带
    box(s, 70, 179, 1780, 184, PANEL2, line=BORD)
    tx(s, 88, 191, 620, 26, [[("现状：关键知识与 know-how（实践经验）没有被有效存储", 14.25, W, True)]], wrap=False)
    tx(s, 1300, 193, 512, 24, [[("散落在文档、图纸与个人头脑中 · 未形成可运营的资产", 10.5, MUT, False)]], align=PP_ALIGN.RIGHT, wrap=False)
    chips = [("项目文档", 88, 232), ("设计图纸", 192, 240), ("工艺记录", 296, 228), ("老师傅经验", 400, 244), ("项目复盘", 520, 236), ("沟通记录", 88, 286)]
    for n, cx, cy in chips:
        wd = int(cw(n, 12)) + 28
        box(s, cx, cy, wd, 44, RGBColor(0x16, 0x18, 0x1B), line=GREY, lw=1.4)
        tx(s, cx, cy, wd, 44, [[(n, 12, RGBColor(0xC8, 0xCB, 0xD0), True)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    arrow(s, 742, 262, 48, 44, pt=22.5)
    cc = [("人走知识走", "经验随人员流动而流失，组织不再复用"),
          ("重复踩坑", "新项目重新摸索，试错成本重复发生"),
          ("AI 缺知识底座", "智能体没有可靠的行业知识可用、可喂")]
    for i, (b, sp_) in enumerate(cc):
        x = 800 + i * 346
        box(s, x, 228, 336, 112, REDBG, line=REDBRD)
        tx(s, x + 16, 240, 300, 24, [[(b, 13, REDTX2, True)]], wrap=False)
        tx(s, x + 16, 268, 306, 60, [[(sp_, 10.5, REDTX3, False)]], ls=1.3)
    # 三步走
    box(s, 70, 375, 1780, 560, PANEL, line=BORD)
    box(s, 70, 375, 1780, 46, CARDH, line=BORD, rnd=False)
    tx(s, 86, 375, 420, 46, [[("知识沉淀三步走（建议路径）", 15, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    tx(s, 1250, 375, 584, 46, [[("先存进来 · 再可信 · 后可验 —— 无溯源不入库", 9.75, MUT, False)]],
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    steps = [
        ("01", "结构化", "STRUCTURE", [("把非结构化的文档、图纸、记录，转换成", "有层次、有关系", "的结构化知识。")],
         [("原料", "非结构化文档 · 图纸 · 过程记录"), ("形态", "知识图谱 · 本体 · 语义映射"), ("关键", "有层次、有关系，而非堆放文件")],
         "非结构化 → 有层次、有关系的结构化", 84),
        ("02", "溯源校验", "VERIFY", [("每一条知识都要", "追溯来源", "，通过校验才能进入知识库。")],
         [("溯源①", "谁写的 —— 作者与责任方"), ("溯源②", "什么时候写的 —— 时效与版本"), ("溯源③", "依据是什么 —— 出处与凭据")],
         "没有溯源的知识，不能进入知识库", 679),
        ("03", "业务评测", "EVALUATE", [("建立", "知识库评估体系", "，用业务测试题不断验证知识库的准确性。")],
         [("工具", "一套业务测试题库"), ("机制", "定期回归 · 持续验证准确性"), ("闭环", "评测不通过 → 回流修正知识")],
         "用业务测试题，不断验证准确性", 1274),
    ]
    for num, name, en, desc, rows, key, x in steps:
        box(s, x, 435, 561, 396, CARD, line=BORD2)
        tx(s, x + 16, 449, 64, 40, [[(num, 22.5, REDTX, True)]], wrap=False)
        tx(s, x + 86, 453, 240, 32, [[(name, 16.5, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        tx(s, x + 440, 457, 105, 22, [[(en, 9, DIM, True)]], align=PP_ALIGN.RIGHT, wrap=False)
        pre, em, post = desc[0]
        tx(s, x + 16, 497, 530, 44, [[(pre, 11.25, BODY, False), (em, 11.25, REDTX, True), (post, 11.25, BODY, False)]], ls=1.25)
        for i, (lb, tt) in enumerate(rows):
            ry = 549 + i * 80
            box(s, x + 16, ry, 529, 72, CHIP, line=BORD3)
            chipbx(s, x + 28, ry + 20, 64, 32, lb, CHIPD, None, SUB, 9.5)
            tx(s, x + 104, ry, 430, 72, [[(tt, 11.25, BODY2, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        box(s, x + 16, 789, 529, 40, REDBG2)
        rect(s, X(x + 16), X(789), X(5), X(40), RED, round_=False)
        tx(s, x + 32, 789, 505, 40, [[(key, 11.6, RGBColor(0xFF, 0xB4, 0xBA), True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    arrow(s, 645, 611, 34, 44, pt=20)
    arrow(s, 1240, 611, 34, 44, pt=20)
    box(s, 84, 845, 1752, 62, REDBGH, line=REDBRD, lw=1.6)
    tx(s, 110, 845, 1240, 62, [[("↺ 持续运营：", 12, REDTX2, True),
        ("业务演进与评测反馈持续回流 —— 重新结构化 · 补充溯源 · 更新题库，知识库不是一次性建成", 12, REDTX3, False)]],
       anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    tx(s, 1380, 845, 440, 62, [[("承接第3页 · 运营团队（“饲养员”）职责的展开", 9.75, FAINT, False)]],
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    verdict(s, "项目判断：",
           [("知识库不是一次性建成的，需要持续运营；没有有效沉淀的知识，智能化就没有可靠的知识底座。", 15, W, True)],
           "边界说明：", "三步走为建议路径；知识形态、溯源字段与评测题库需按行业场景裁剪；涉及具体客户数据先确认使用边界。",
           "来源：U-03 用户观点 + 项目推导，详见 research/slide-04-evidence.md")

# ============================================================ 第5页 人机协同边界
def s5(prs):
    s = dark_slide(prs,
        "人机协同的边界由错误代价决定：最关键的按钮，必须掌握在人手上",
        "生成文稿、数据分析可放手；调度建议、工艺参数要复核；设备操作、安全与对外承诺必须人工确认——按三级错误代价定义协同边界",
        "洞察分析｜人机协同")
    box(s, 70, 179, 1780, 600, PANEL, line=BORD)
    box(s, 70, 179, 1780, 46, CARDH, line=BORD, rnd=False)
    tx(s, 86, 179, 460, 46, [[("协同边界三级划分（按错误代价）", 15, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    tx(s, 1250, 179, 584, 46, [[("划分依据不是模型能力，而是错误的业务后果", 9.75, MUT, False)]],
       align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    # 梯度轴
    box(s, 86, 238, 1748, 40, RGBColor(0x14, 0x16, 0x18), line=BORD)
    def axg(x, ltxt, lred, lin_rev, rtxt, rred):
        tc1 = RGBColor(0xFF, 0x7B, 0x84) if lred else FAINT
        tc2 = RGBColor(0xFF, 0x7B, 0x84) if rred else FAINT
        lb = 11.25
        w1 = int(cw(ltxt, 11.25)) + 10
        tx(s, x, 248, w1, 20, [[(ltxt, lb, tc1, True)]], wrap=False)
        if lin_rev:
            rect(s, X(x + w1 + 8), X(257), X(43), X(3), RED, round_=False)
            rect(s, X(x + w1 + 51), X(257), X(43), X(3), GREY, round_=False)
        else:
            rect(s, X(x + w1 + 8), X(257), X(86), X(3), RED, round_=False)
        tx(s, x + w1 + 100, 248, 40, 20, [[(rtxt, lb, tc2, True)]], wrap=False)
        return x + w1 + 148
    nx = axg(106, "错误代价", False, False, "高", True)
    rect(s, X(nx + 6), X(249), Pt(1.2), X(20), BORD3, round_=False)
    nx = axg(nx + 22, "AI 自主度", True, True, "低", False)
    rect(s, X(nx + 6), X(249), Pt(1.2), X(20), BORD3, round_=False)
    axg(nx + 22, "人工确认度", False, False, "高", True)
    # 三级卡
    cols = [
        dict(x=86, lv="L1", name="错误无所谓", mode="可放手", hot=0,
             scene=["生成文稿", "做数据分析"],
             rows=[("机制", "AI 主执行，人抽查结果；可批量并行"),
                   ("落点", "系统开“自动执行模式”：批量直接产出，结果抽检"),
                   ("为什么", "可重跑、可丢弃、结果可快速检验，错误代价近零")]),
        dict(x=673, lv="L2", name="错误会返工", mode="需复核", hot=1,
             scene=["调度建议", "工艺参数推荐"],
             rows=[("机制", "AI 出建议，人审核确认后才执行"),
                   ("落点", "系统开“建议模式”：建议进工作台，由人逐条采纳"),
                   ("为什么", "返工有成本、影响生产节奏，但不伤人、不损设备")]),
        dict(x=1260, lv="L3", name="错误要出事故", mode="必须人工确认", hot=2,
             scene=["设备操作", "安全相关", "对外承诺"],
             rows=[("机制", "AI 只辅助准备信息，执行前由人工逐项确认"),
                   ("落点", "系统开“门禁模式”：执行隔离在人工确认之后，全程留痕审计"),
                   ("为什么", "伤人、损设备、对外担责——后果不可逆、责任不可让渡")]),
    ]
    for c in cols:
        x = c["x"]; wd = 573 if c["hot"] < 2 else 574
        if c["hot"] == 2:
            box(s, x, 290, wd, 476, REDBGH2, line=REDBRD, lw=2)
        else:
            box(s, x, 290, wd, 476, CARD, line=BORD2)
            if c["hot"] == 1:
                rect(s, X(x), X(290), X(wd), X(4), REDLN, round_=False)
        chipbx(s, x + 15, 305, 52, 32, c["lv"],
               CHIPD if c["hot"] == 0 else (REDBG2 if c["hot"] == 1 else REDD),
               None, SUB if c["hot"] == 0 else (REDTX2 if c["hot"] == 1 else W), 10.5)
        tx(s, x + 80, 305, 280, 32, [[(c["name"], 15.75, W, True)]], anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        mw = int(cw(c["mode"], 11.25)) + 40
        if c["hot"] == 2:
            chipbx(s, x + wd - mw - 15, 307, mw, 30, c["mode"], RED, RED, W, 11.25)
        else:
            box(s, x + wd - mw - 15, 307, mw, 30, None, line=REDBRD if c["hot"] == 1 else GREY, lw=1.2)
            tx(s, x + wd - mw - 15, 307, mw, 30, [[(c["mode"], 11.25, REDTX2 if c["hot"] == 1 else MUT, True)]],
               align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, wrap=False)
        sx = x + 15
        for scn in c["scene"]:
            swd = int(cw(scn, 11.25)) + 28
            if c["hot"] == 2:
                chipbx(s, sx, 355, swd, 40, scn, REDBG2, REDBRD, RGBColor(0xFF, 0xB9, 0xBE), 11.25)
            else:
                chipbx(s, sx, 355, swd, 40, scn, CHIP, BORD3, BODY2, 11.25)
            sx += swd + 12
        for i, (lb, tt) in enumerate(c["rows"]):
            ry = 408 + i * 122
            if c["hot"] == 2:
                box(s, x + 15, ry, wd - 30, 108, REDBG, line=REDBRD)
            else:
                box(s, x + 15, ry, wd - 30, 108, CHIP, line=BORD3)
            chipbx(s, x + 27, ry + 38, 64, 32, lb, CHIPD if c["hot"] < 2 else REDBG2, None,
                   SUB if c["hot"] < 2 else REDTX2, 9.5)
            tx(s, x + 103, ry, wd - 133, 108, [[(tt, 11.6, BODY2, True)]], anchor=MSO_ANCHOR.MIDDLE, ls=1.25)
    # 关键按钮规则带
    box(s, 70, 797, 1780, 112, REDBG, line=RED, lw=2)
    from pptx.enum.shapes import MSO_SHAPE
    o = s.shapes.add_shape(MSO_SHAPE.OVAL, X(92), X(820), X(68), X(68))
    o.fill.background(); o.line.color.rgb = RED; o.line.width = Pt(2.4); o.shadow.inherit = False
    d = s.shapes.add_shape(MSO_SHAPE.OVAL, X(115), X(843), X(22), X(22))
    d.fill.solid(); d.fill.fore_color.rgb = RED; d.line.fill.background(); d.shadow.inherit = False
    tx(s, 178, 812, 900, 40, [[("最关键的按钮，必须掌握在人的手上——而不是 AI 的手上", 19.5, RGBColor(0xFF, 0x55, 0x60), True)]], wrap=False)
    tx(s, 178, 858, 900, 26, [[("错误要出事故的场景：AI 可以准备、建议、预警，但确认与执行的最终控制权在人", 11, REDTX3, False)]], wrap=False)
    rc = [("放权要有据：", "低代价场景以验证记录为依据，逐步扩大 AI 自主"),
          ("收权不可移：", "事故级场景的人工确认权，不可下放给 AI")]
    for i, (b, t) in enumerate(rc):
        ry = 811 + i * 52
        box(s, 1130, ry, 700, 44, RGBColor(0x24, 0x14, 0x16), line=REDBRD)
        tx(s, 1146, ry, 676, 44, [[(b, 11.25, REDTX2, True), (t, 11.25, RGBColor(0xE8, 0xC7, 0xCA), False)]],
           anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    verdict(s, "项目判断：",
           [("协同边界本质是责任边界——错误代价越大，确认权越要收回到人；放权以验证为据，收权以后果为界。", 15, W, True)],
           "边界说明：", "三级划分为典型分级，具体边界须结合行业安全规程与监管要求划定；放权调整以验证记录为依据，事故级确认权不可下放。",
           "来源：U-04 用户观点 + 项目推导，详见 research/slide-05-evidence.md")

# ============================================================ 构建
def main():
    from ppt_kit import new_prs
    prs = new_prs()
    for fn in (s1, s2, s3, s4, s5):
        fn(prs)
    # 几何自检：所有形状在画布内
    W, H = prs.slide_width, prs.slide_height
    tol = 10000
    bad = []
    for i, s in enumerate(prs.slides, 1):
        for sh in s.shapes:
            if sh.left is None:
                continue
            if sh.left < -tol or sh.top < -tol or sh.left + sh.width > W + tol or sh.top + sh.height > H + tol:
                bad.append((i, sh.shape_type, sh.left, sh.top))
    out = "/Users/apple/SocratesAI/output/行业智能化总结1.0-可编辑.pptx"
    prs.save(out)
    print("slides:", len(prs.slides), "| 16:9:", abs(prs.slide_width / prs.slide_height - 16 / 9) < 0.01)
    print("out-of-bounds shapes:", len(bad), bad[:8])
    print("saved:", out)

if __name__ == "__main__":
    main()
