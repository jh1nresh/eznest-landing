# EZNest landing — 視覺設計包（DRAFT，未核准）
日期 2026-10-27 ｜ DESIGN ｜ 創辦人 14:27 CST：「先做 landing 然後 套入 output.jeezlabs.io 的視覺風格 加入 colorfigures 的動畫 講解 nesting 還有 Output」；14:31：直接用 Colorfigures skill，不列候選。
本資料夾**只有草稿檔**：沒有建 repo、沒有建 Vercel 專案、沒有改 DNS、沒有寄出任何東西（這些要創辦人親口說）。NestOS 不碰。

## 資料夾
| 路徑 | 內容 |
|---|---|
| `tokens/` | `tokens.json`（每個值附來源；`inferred` 標記推導值）、`tokens.css`（可直接 `<link>`）、`assets/Archivo.ttf`（SIL OFL，自架）、`preview.html`＋`preview-1440.png`＋`preview-390.png` |
| `animation-research.md` | Colorfigures 的出處、技術、授權（只講已確認的那一個，無候選清單） |
| `nesting-animation-script.md` | 分鏡（時間碼／緩動／英文標籤）、計數器風格、橋接 OUTPUT、循環、CSS/SVG vs Lottie、效能預算、手機版、reduced-motion、no-JS、測試紀錄 |
| `prototype/nesting.html`、`prototype/output-handoff.html` | 可運作的原型（合成形狀；`?t=秒`、`?embed=1`、`?autoplay=1`、`?rm=1`）；`stills/` 靜態分鏡（WebP，桌機／手機）；`shots/` 測試截圖 |
| `layout/` | `index.html`＋`layout.css` 靜態 landing 草稿；`landing-1440-full.png`、`landing-390-full.png`、`section-{1440,390}-{hero,how,nesting,setup,output,faq,join}.png` |
| `figures/src/` | 兩張圖的來源（`nesting.js`、`output.js`、`embed.css`） |
| `vendor/colorfigures/` | 引擎 `core.js`（未修改，與 skill 的副本 md5 相同）、MIT `LICENSE`、upstream README |
| `build/` | 重建腳本：`build_tokens.py`、`pack.py`（產生 `parts.json`，需 shapely）、`build_figures.py`、`render_layout.py`、`stills.py`、`test_fig.py` |
| `raw/`、`research/` | 2026-10-27 14:29 CST 抓取的 output.jeezlabs.io 原始 HTML/CSS/截圖與 Colorfigures 範例（第三方內容，僅作依據） |

重建：`python3 build/build_tokens.py && /workspace/.venv-nest/bin/python build/pack.py && python3 build/build_figures.py && python3 build/stills.py && python3 build/render_layout.py`（Playwright 為系統 python3）。

## 授權與署名（Colorfigures）
Animations built with Colorfigures — **april-zhu.com/colorfigures**（https://april-zhu.com/colorfigures）。

    MIT License
    Copyright (c) 2026 April Zhu (Colorfigures: colour, hand-drawn style, 3D props, template, examples)
    Copyright (c) 2026 April Zhu (iso-glow, on which Colorfigures is based)
    Copyright (c) 2026 Tolga Cohce (iso-figure, on which iso-glow is based)
    （完整條文：`vendor/colorfigures/LICENSE`，頁面副本 `layout/LICENSE-colorfigures.txt`）

版權與授權聲明已放在：本 README、`layout/` 每頁頁尾（credit 行＋Licences 連結）、`prototype/*.html` 檔頭註解、`vendor/`。Archivo：SIL Open Font License（`tokens/assets/`）。

## 自我檢查（5 條）
1. **Token 工程可用** — 通過。`tokens.json`/`tokens.css` 對應 output.jeezlabs.io 2026-10-27 14:29 CST 的線上 CSS；每個值有來源（`live`／`adopted 2026-10-26`／`inferred`）；Colorfigures 配色的 m/d 色階用引擎公式重算並標 `inferred`。1440 與 390 截圖在 `tokens/preview-*.png`。**未驗證**：Eng 實際接進專案；OUTPUT 站日後改版會漂移。
2. **分鏡＋時長** — 通過。圖 A 13.6 s（6 幕）、圖 B 9.0 s（4 幕），表格有時間碼、緩動、動什麼、英文標籤、說明字；原型在多個時間點、1440／390、reduced-motion 下測過（`nesting-animation-script.md` §8）。效能為 headless 量測，**實機（Safari／iOS／低階手機）未測**。
3. **手機＋reduced-motion 備援** — 通過。390 無橫向捲動、按鈕 ≥ 44 px；reduced-motion：不自動播放、步驟鈕直接跳到結束狀態、頁面改顯示靜態分鏡；no-JS：`<noscript>` 顯示靜態分鏡；暫停鈕、離屏暫停。**手機上圖內零件偏小**，見決定 (n)。
4. **與 HoP 驗收檔無衝突** — 已逐條對照 `/workspace/shared/hop/2026-10-27-eznest-landing-acceptance.md`（全文讀過）。A-1 合成形狀；A-2 無 %／數字，圖旁有「Illustration with synthetic shapes. Not a measurement.」；A-3 每幕一行字、靜態圖、暫停鈕；A-4 390 無橫向捲動；A-5/A-6 OUTPUT 段貼著有 sandbox 句；A-7 頁面與圖無金流字眼（已 grep）；A-8 沒說 EZNest 會接 OUTPUT 單／沒有店數；A-9 授權與署名齊全；G-2 字型自架、無第三方請求；G-3 產品名由單一常數（`data-product`）；§4 無下載／Get 鈕，主 CTA「Join the test list」；§3 無競品比較；§2 受限宣稱（免費、開源、無帳號、檔案不離開本機、區網店網路、更新、授權、製作者）只放標示「gated」的占位或不寫。
   **有衝突或需裁決的點（我取較嚴格的讀法）**：①A-2（不得有 %）vs 任務說可「illustrative」節省 → 不顯示 %；②A-6 要求 sandbox 句、句子裡常會用到 escrow，A-7 禁此字 → 用「OUTPUT is currently a pilot on a test network (devnet sandbox). It does not offer production printing.」；③頁尾「by OUTPUT／Open source」屬 gated → 頁尾只有產品名、maker 占位、Privacy/Contact/Licences、Colorfigures 署名。
5. **無私有樣本洩漏** — 通過（見下）。
   grep（`layout/ prototype/ figures/ tokens/ build/ animation-research.md nesting-animation-script.md README.md`，不含 `raw/ research/ vendor/` 的第三方內容）：私有樣本代號（任務所列的那組編號）0 筆（模式搜尋唯一命中是 JS 變數 `s2`，大小寫不敏感造成的誤報）；任務所列禁用的實際捲筒寬度數字 0 筆；真實店名／競品 0 筆；`EZ Designs` 在 layout／原型／圖 0 筆；金流字（escrow／payment／USDC／Solana／`+$`／income／託管／付款）0 筆；download／Get／下載 0 筆；百分比 0 筆；`mm` 只出現在「abstract units, not millimetres」註解。零件全為 `pack.py` 隨機產生的幾何，未讀取任何真實檔案；圖片無 EXIF。唯一例外：`tokens/tokens.json` 與 `build_tokens.py` 的來源路徑含先前稽核資料夾名 `2026-10-26-output-style-from-nestify`（只是引用路徑，不是比較宣稱，若要零出現「Nestify」，需先改名該資料夾，我不能動）。

## 開放決定（創辦人／CEO／HoP）
- (a) 頁尾：「by OUTPUT」「Open source」何時可放（gated，HoP §2）。
- (b) 是否永遠不顯示節省 %？（HoP A-2；目前＝不顯示）
- (c) 產品名「EZNest／Ez Nest」與 EZ Designs 的同意／署名（D-1、D-2）；頁尾 maker 行目前是 `[maker line, to be decided]`。
- (d) OUTPUT 段的位置與 sandbox 措辭（A-6 vs A-7）；它是否呈現為「另一個試辦網路」（目前＝是，且寫明 EZNest 這版不會送任何東西到 OUTPUT）。
- (e) Colorfigures：只用引擎、不改核心；商用前要不要請人再確認 MIT 範圍與署名位置。
- (f) 語言：目前英文；是否加 zh-TW 版。
- (g) CTA「Join the test list」的後端與聯絡信箱（D-9）；目前有「DRAFT」標籤。
- (h) landing 的家：新 repo＋jeezlabs.io 子網域——**尚未建立**，需創辦人明說。
- (i) 「SHORTER」標籤與「In this example the roll used gets shorter」的措辭要 HoP 審；基準「隨機列排的中位數」是否可接受（`Lb 110.0 → Ln 86.9`，抽象單位，不顯示）。
- (j) 設定名（Material width、Minimum gap、Hot folder、Cut line colour、Units）需 Eng 對照實際介面（W-1）；Hot folder 字幕、店網路（W-5）、更新（W-3）段需要 Eng／HoP 證據才能公開。
- (k) 目前 FAQ「Mac？」答覆＝「Windows version only, no Mac installer」。
- (l) 與 OUTPUT 站共用字型（Archivo OFL）是否直接沿用，或 EZNest 另外選。
- (m) Lighthouse／真機測試由 QA／Eng 排。
- (n) 手機圖內零件偏小：要局部裁切還是改豎向構圖？
- (o) 作業揭露：我曾 `rm -f /tmp/chk.png`（那是共用 /tmp，可能是別的 agent 的檔案；我當時是想清掉自己的暫存圖）；此外 `/workspace/ez_*.png`、`/workspace/ez_*.log` 是我放在 BASE 之外的暫存檔。
