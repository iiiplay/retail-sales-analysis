# 零售銷售分析（Retail Sales Analysis）

用 Python（pandas / matplotlib / seaborn）分析兩間分店、四項 3C 商品在 2026 年上半年的每日銷售資料，產出圖表與正式 PDF 分析報告。

## 主要發現

| 指標 | 數值 |
|---|---|
| 分析期間 | 2026/01/01 – 2026/06/30（1,448 筆紀錄） |
| 總銷售數量 | 14,758 件 |
| 總營收 | 約 12,412 萬元 |
| 總獲利 | 約 3,218 萬元（毛利率 25.9%） |

- **台北店**營收約為桃園店的 1.84 倍，毛利率 30.3%，桃園店只有 17.9%。
- **筆電與手機**合計貢獻約 85% 營收；**耳機**銷量最高，但因為單價低，營收貢獻有限。
- 月營收從 1 月到 6 月成長約 46%。
- 單日單店單品銷量平均 10.19 件、中位數 9 件，分佈右偏。

完整分析見 [`reports/sales_report.pdf`](reports/sales_report.pdf)。

## 圖表

| | |
|---|---|
| ![各分店營收](images/store_revenue.png) | ![分店銷量與獲利](images/store_profit.png) |
| ![商品銷量](images/product_sales.png) | ![銷量分佈](images/sales_distribution.png) |

![各分店各商品營收](images/product_revenue.png)

## 專案結構

```
retail-sales-analysis/
├── README.md
├── analysis.ipynb          # 分析筆記本（執行後輸出 images/ 中的圖）
├── requirements.txt
├── data/
│   ├── sales.csv           # 主要分析資料：每日銷售紀錄
│   ├── products.csv        # 練習用：季度商品銷量
│   └── scores.csv          # 練習用：成績資料（直方圖練習）
├── images/                 # 圖表輸出
└── reports/
    ├── build_report.py     # 產生 PDF 報告的腳本
    └── sales_report.pdf    # 正式分析報告
```

## 資料欄位（`data/sales.csv`）

| 欄位 | 說明 |
|---|---|
| date | 銷售日期 |
| product / category | 商品 / 類別 |
| store | 分店（台北、桃園） |
| quantity | 銷售數量 |
| price | 單價 |
| revenue | 營收（quantity × price） |
| cost / profit | 成本 / 獲利 |

## 如何執行

```bash
pip install -r requirements.txt

# 1. 執行筆記本，產生 images/ 中的圖表
jupyter nbconvert --to notebook --execute --inplace analysis.ipynb

# 2. 產生 PDF 報告
python reports/build_report.py
```

> 圖表與報告使用「微軟正黑體」（Windows 內建）顯示中文。如果在 macOS / Linux 上執行，需要修改 notebook 與 `build_report.py` 裡的字型設定。

## 使用技術

- **pandas**：資料讀取、`groupby` 彙總、`agg` 多重統計
- **matplotlib**：長條圖、堆疊/並列長條圖、雙 Y 軸（`twinx`）、直方圖
- **seaborn**：`barplot`（`hue` 分組）、`histplot`
- **reportlab**：產生 PDF 報告
