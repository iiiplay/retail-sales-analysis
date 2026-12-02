"""產生正式版銷售分析報告 reports/sales_report.pdf。

用法（於專案根目錄執行，需先跑過 analysis.ipynb 產生 images/）：
    python reports/build_report.py
"""
from datetime import date
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "images"
OUT = ROOT / "reports" / "sales_report.pdf"

# ---------- 字型（Windows 微軟正黑體） ----------
FONT_DIR = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("JhengHei", str(FONT_DIR / "msjh.ttc"), subfontIndex=0))
pdfmetrics.registerFont(TTFont("JhengHei-Bold", str(FONT_DIR / "msjhbd.ttc"), subfontIndex=0))

PRIMARY = colors.HexColor("#1F3A5F")
ACCENT = colors.HexColor("#4682B4")
LIGHT = colors.HexColor("#EEF3F8")
GREY = colors.HexColor("#666666")

base = dict(fontName="JhengHei", wordWrap="CJK")
S = {
    "body": ParagraphStyle("body", fontSize=10.5, leading=17, spaceAfter=6, **base),
    "h1": ParagraphStyle("h1", fontName="JhengHei-Bold", fontSize=16, leading=22,
                         textColor=PRIMARY, spaceBefore=6, spaceAfter=10, wordWrap="CJK"),
    "h2": ParagraphStyle("h2", fontName="JhengHei-Bold", fontSize=12.5, leading=18,
                         textColor=ACCENT, spaceBefore=8, spaceAfter=6, wordWrap="CJK"),
    "caption": ParagraphStyle("caption", fontSize=9, leading=13, textColor=GREY,
                              alignment=TA_CENTER, spaceAfter=10, **base),
    "bullet": ParagraphStyle("bullet", fontSize=10.5, leading=17, leftIndent=14,
                             bulletIndent=2, spaceAfter=3, **base),
    "cell": ParagraphStyle("cell", fontSize=9.5, leading=13, **base),
}


def P(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items):
    return [Paragraph(t, S["bullet"], bulletText="•") for t in items]


def fig(name, caption, width=15 * cm):
    path = IMG / f"{name}.png"
    img = Image(str(path))
    ratio = img.imageHeight / img.imageWidth
    img.drawWidth, img.drawHeight = width, width * ratio
    return [img, P(caption, "caption")]


def table(rows, col_widths, header=True):
    data = [[Paragraph(str(c), S["cell"]) for c in r] for r in rows]
    t = Table(data, colWidths=col_widths, hAlign="CENTER")
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B0BEC5")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), LIGHT)]
    t.setStyle(TableStyle(style))
    return t


def wan(x):
    return f"{x / 10000:,.0f} 萬"


def pct(x):
    return f"{x * 100:.1f}%"


# ---------- 數據 ----------
df = pd.read_csv(ROOT / "data" / "sales.csv", encoding="utf-8-sig", parse_dates=["date"])
tot = df[["quantity", "revenue", "cost", "profit"]].sum()
store = df.groupby("store")[["quantity", "revenue", "profit"]].sum()
store["margin"] = store["profit"] / store["revenue"]
store = store.sort_values("revenue", ascending=False)
prod = df.groupby("product")[["quantity", "revenue", "profit"]].sum()
prod["margin"] = prod["profit"] / prod["revenue"]
prod["unit_price"] = prod["revenue"] / prod["quantity"]
prod = prod.sort_values("revenue", ascending=False)
monthly = df.groupby(df["date"].dt.month)["revenue"].sum()
q = df["quantity"]

period = f"{df['date'].min():%Y/%m/%d} – {df['date'].max():%Y/%m/%d}"
top_store, low_store = store.index[0], store.index[-1]
top_prod_rev = prod.index[0]
top_prod_qty = prod["quantity"].idxmax()
rev_share_top2 = prod["revenue"].iloc[:2].sum() / tot["revenue"]
growth = monthly.iloc[-1] / monthly.iloc[0] - 1


# ---------- 頁首頁尾 ----------
def on_page(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(0.6)
    canvas.line(2 * cm, h - 1.5 * cm, w - 2 * cm, h - 1.5 * cm)
    canvas.setFont("JhengHei", 8.5)
    canvas.setFillColor(GREY)
    canvas.drawString(2 * cm, h - 1.3 * cm, "零售銷售分析報告")
    canvas.drawRightString(w - 2 * cm, h - 1.3 * cm, period)
    canvas.drawCentredString(w / 2, 1.2 * cm, f"第 {doc.page} 頁")
    canvas.restoreState()


def on_cover(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setFillColor(PRIMARY)
    canvas.rect(0, h - 11 * cm, w, 11 * cm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("JhengHei-Bold", 30)
    canvas.drawString(2.2 * cm, h - 6 * cm, "零售銷售分析報告")
    canvas.setFont("JhengHei", 14)
    canvas.drawString(2.2 * cm, h - 7.3 * cm, "Retail Sales Analysis Report")
    canvas.setFont("JhengHei", 11)
    canvas.drawString(2.2 * cm, h - 9 * cm, f"分析期間：{period}")
    canvas.setFillColor(GREY)
    canvas.setFont("JhengHei", 10)
    canvas.drawString(2.2 * cm, 3 * cm, f"報告產出日期：{date.today():%Y/%m/%d}")
    canvas.drawString(2.2 * cm, 2.4 * cm, "資料來源：data/sales.csv　｜　分析工具：Python（pandas / matplotlib / seaborn）")
    canvas.restoreState()


# ---------- 內容 ----------
story = [Spacer(1, 12.5 * cm)]
story += [
    P("報告目錄", "h2"),
    table([
        ["章節", "內容"],
        ["一、執行摘要", "關鍵指標與主要發現"],
        ["二、資料說明", "資料範圍、欄位與分析方法"],
        ["三、分店績效分析", "營收、銷量與獲利比較"],
        ["四、商品績效分析", "商品銷量與分店別營收"],
        ["五、銷量分佈分析", "單日單店單品銷量分佈"],
        ["六、結論與建議", "營運建議與後續分析方向"],
    ], [5 * cm, 10 * cm]),
    PageBreak(),
]

# 一、執行摘要
story += [
    P("一、執行摘要", "h1"),
    P(f"本報告分析 {period} 期間，{len(store)} 間分店、{len(prod)} 項商品，共 {len(df):,} 筆每日銷售紀錄。"
      "以下為整體關鍵指標："),
    table([
        ["指標", "數值"],
        ["總銷售數量", f"{tot['quantity']:,} 件"],
        ["總營收", f"{tot['revenue']:,} 元（約 {wan(tot['revenue'])}）"],
        ["總成本", f"{tot['cost']:,} 元"],
        ["總獲利", f"{tot['profit']:,} 元（約 {wan(tot['profit'])}）"],
        ["整體毛利率", pct(tot["profit"] / tot["revenue"])],
    ], [5 * cm, 10 * cm]),
    Spacer(1, 10),
    P("主要發現", "h2"),
]
story += bullets([
    f"<b>{top_store}</b>營收 {wan(store.loc[top_store, 'revenue'])}，約為{low_store}的 "
    f"{store.loc[top_store, 'revenue'] / store.loc[low_store, 'revenue']:.2f} 倍；"
    f"毛利率 {pct(store.loc[top_store, 'margin'])}，明顯高於{low_store}的 {pct(store.loc[low_store, 'margin'])}。",
    f"<b>{prod.index[0]}</b>與<b>{prod.index[1]}</b>合計貢獻 {pct(rev_share_top2)} 營收，為核心營收來源。",
    f"<b>{top_prod_qty}</b>銷量最高（{prod.loc[top_prod_qty, 'quantity']:,} 件），但單價低，營收貢獻有限。",
    f"月營收由 1 月的 {wan(monthly.iloc[0])} 成長至 6 月的 {wan(monthly.iloc[-1])}，增幅 {pct(growth)}。",
    f"單日單店單品銷量平均 {q.mean():.2f} 件、中位數 {q.median():.0f} 件，呈右偏分佈。",
])
story.append(PageBreak())

# 二、資料說明
story += [
    P("二、資料說明", "h1"),
    P("資料範圍", "h2"),
    P(f"期間 {period}（共 {df['date'].nunique()} 天）；分店：{'、'.join(store.index)}；"
      f"商品：{'、'.join(prod.index)}；類別：{'、'.join(df['category'].unique())}。"),
    P("欄位定義", "h2"),
    table([
        ["欄位", "說明"],
        ["date", "銷售日期"],
        ["product / category", "商品名稱 / 商品類別"],
        ["store", "分店"],
        ["quantity", "當日銷售數量（件）"],
        ["price", "銷售單價（元）"],
        ["revenue", "營收 = quantity × price"],
        ["cost / profit", "成本 / 獲利 = revenue - cost"],
    ], [5 * cm, 10 * cm]),
    P("分析方法", "h2"),
]
story += bullets([
    "以 pandas 的 groupby 依分店、商品彙總銷量、營收與獲利。",
    "以 matplotlib / seaborn 繪製長條圖、雙 Y 軸圖與直方圖。",
    "金額以「萬元」呈現，毛利率 = 獲利 ÷ 營收。",
])
story.append(PageBreak())

# 三、分店績效
store_rows = [["分店", "銷售數量", "營收", "獲利", "毛利率"]] + [
    [s, f"{r.quantity:,.0f}", wan(r.revenue), wan(r.profit), pct(r.margin)]
    for s, r in store.iterrows()
]
story += [P("三、分店績效分析", "h1"), table(store_rows, [3 * cm, 3 * cm, 3 * cm, 3 * cm, 3 * cm]),
          Spacer(1, 10)]
story += fig("store_revenue", "圖 1　各分店營收比較（萬元）", 12 * cm)
story += fig("store_profit", "圖 2　各分店銷售數量與獲利比較（長條：數量；折線：獲利）", 13 * cm)
story += bullets([
    f"{top_store}在銷量、營收與獲利三項指標皆領先。",
    f"兩店獲利差距（{store.loc[top_store, 'profit'] / store.loc[low_store, 'profit']:.1f} 倍）大於營收差距，"
    f"顯示{low_store}的成本結構偏高，是毛利率較低的主因。",
])
story.append(PageBreak())

# 四、商品績效
prod_rows = [["商品", "銷售數量", "平均單價", "營收", "毛利率"]] + [
    [p, f"{r.quantity:,.0f}", f"{r.unit_price:,.0f}", wan(r.revenue), pct(r.margin)]
    for p, r in prod.iterrows()
]
story += [P("四、商品績效分析", "h1"), table(prod_rows, [3 * cm, 3 * cm, 3 * cm, 3 * cm, 3 * cm]),
          Spacer(1, 10)]
story += fig("product_sales", "圖 3　各商品銷售數量總計", 8.5 * cm)
story += fig("product_revenue", "圖 4　各分店各商品營收比較（萬元）", 14 * cm)
story += bullets([
    f"{top_prod_rev}營收最高，{top_prod_qty}銷量最高：銷量與營收的排名明顯不同，反映單價差異。",
    "各商品毛利率相近（約 26%），營收差異主要來自單價與銷量，而非利潤率。",
    f"所有商品在{top_store}的營收皆高於{low_store}，分店差距不集中在單一商品。",
])
story.append(PageBreak())

# 五、銷量分佈
story += [P("五、銷量分佈分析", "h1")]
story += fig("sales_distribution", "圖 5　單日單店單品銷量分佈（紅線：平均值；綠線：眾數）", 13 * cm)
story += [table([
    ["統計量", "平均", "中位數", "眾數", "標準差", "最小", "最大"],
    ["銷量（件）", f"{q.mean():.2f}", f"{q.median():.0f}", "、".join(map(str, q.mode().tolist())),
     f"{q.std():.2f}", f"{q.min()}", f"{q.max()}"],
], [2.6 * cm] + [2.1 * cm] * 6), Spacer(1, 10)]
story += bullets([
    f"平均值大於中位數與眾數，分佈右偏：一半的紀錄落在 {q.quantile(.25):.0f}–{q.quantile(.75):.0f} 件"
    "（四分位距），少數高銷量日拉高平均。",
    f"最大單日銷量 {q.max()} 件，可進一步檢視是否對應促銷或節慶，作為備貨參考。",
])
story.append(PageBreak())

# 六、結論與建議
story += [P("六、結論與建議", "h1"), P("結論", "h2")]
story += bullets([
    f"{top_store}為主要營收與獲利來源；{low_store}毛利率偏低，是整體獲利的主要改善空間。",
    f"{prod.index[0]}、{prod.index[1]}為高單價核心商品；{top_prod_qty}、{prod.index[-1]}以量取勝但營收占比低。",
    "上半年營收呈逐月成長趨勢。",
])
story += [P("營運建議", "h2")]
story += bullets([
    f"<b>檢視{low_store}成本結構</b>：比對兩店同商品的進貨成本與售價，找出毛利率落差來源。",
    "<b>高單價商品帶動周邊</b>：以手機、筆電搭配耳機、鍵盤組合銷售，提升客單價。",
    "<b>依銷量分佈備貨</b>：以中位數作為日常備貨基準，並針對高銷量日預留安全庫存。",
])
story += [P("後續分析方向", "h2")]
story += bullets([
    "加入星期、節慶與促銷資訊，分析銷量的時間型態。",
    "延長資料期間，觀察季節性並建立銷量預測模型。",
])

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                        topMargin=2 * cm, bottomMargin=2 * cm,
                        title="零售銷售分析報告", author="retail-sales-analysis")
doc.build(story, onFirstPage=on_cover, onLaterPages=on_page)
print(f"已產生 {OUT}")
