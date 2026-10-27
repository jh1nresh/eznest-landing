# Nesting 動畫腳本＋OUTPUT 說明幕（分鏡、時間碼、預算、降級）
日期 2026-10-27 ｜ 作者 DESIGN ｜ draft ｜ 原型：`prototype/nesting.html`（圖 A）、`prototype/output-handoff.html`（圖 B）｜ 引擎：Colorfigures（April Zhu, MIT，見 `animation-research.md`）
全部形狀是合成的（`build/pack.py` 產生 14 個抽象零件：圓角矩形、圓、六邊形、膠囊、三角、星、半圓），**單位是抽象單位，不是毫米；沒有任何真實尺寸、檔名或私有樣本。**

## 0. 控制與網址參數（Eng 用）
`?embed=1`（隱藏標題／控制，供 iframe）｜`?autoplay=1`（進入視窗才播，離開視窗或分頁隱藏即暫停）｜`?t=秒`（定格在某時間，測試與靜態分鏡用）｜`?rm=1`（強制 reduced-motion）｜`window.seek(t)`（錄影用）。
**主時鐘是純函式**：畫面上每個姿態都是 `st.t`（秒）的函式，所以可以任意定格、倒帶、截圖，不依賴累積狀態。

## 1. 圖 A：nesting（總長 13.6 s）
時間碼＝`figures/src/nesting.js` 的 `EZ_T`／`EZ_E`。緩動：**expo-out 四次方**（`ezOut`，近似 OUTPUT 的 `cubic-bezier(.16,1,.3,1)`）；**stepped**＝`ezQuant(k,8)`（8 格跳動，近似 `steps(8)`）。

| 幕 | 時間 | 動什麼 | 緩動 | 英文標籤（畫面上） | 說明字（螢幕閱讀器可讀，aria-live） |
|---|---|---|---|---|---|
| 0 散件 | 0.0–1.0 | 靜止：14 個零件散在左下的托盤，捲筒在後方，螢幕顯示 READY | — | MATERIAL WIDTH（指向捲筒）、PARTS | Loose parts and one roll of material. / Synthetic shapes. Illustration, not a measurement. |
| 1 排列成列 | 1.0–4.4（E1） | 零件依序跳上板材，排成簡單的列；每件跳 0.62 s、間隔 0.17 s；跳高 9 單位 | expo-out；弧線高度 `sin(πk)` | ROW LAYOUT；螢幕 ROWS | First, parts go into rows. / A simple row layout. The roll runs long. |
| 2 Nesting | 4.4–8.1（E2） | 4.7 s 起零件旋轉並鑽到緊密位置（每件 0.9 s、間隔 0.12 s、跳高 3.2）；5.2 s 起「長度旗標」在 2.6 s 內由列排長度滑到 nest 長度；被騰出的尾段變成藍底虛線區 | 零件 expo-out、旗標 expo-out | NESTING；當尾段 >18 單位時出現 SHORTER；螢幕 NEST | Nesting turns and tucks the same parts together. / In this example the roll used gets shorter. Not a measurement. |
| 3 切割線 | 8.1–10.1（E3） | 8.3 s 起每個零件外圈出現一條藍色切割線（偏移約 1 單位），1.5 s 內依序描線；每條 8 格階梯，描線用 `pathLength=1` 的 `stroke-dashoffset` | stepped(8) | CUT LINES、MIN GAP（指向最近的兩零件之間） | Cut lines follow each part, with a minimum gap between them. / You set the gap once. |
| 4 熱資料夾 | 10.1–12.3 | 10.2 s 盒蓋掀開（0.4 s）；10.6–11.6 s 一張「工作卡」沿拋物線飛向盒子；11.6–11.95 s 縮小落入；11.9–12.3 s 蓋上，指示燈轉白 | 卡片 expo-out + 拋物線；蓋子線性 | HOT FOLDER；螢幕 EXPORT | The file goes into the folder you choose. / The Hot folder is a setting. Illustration only. |
| 5 橋接 | 12.3–13.6 | 3 個 8 單位藍色方塊從盒子往畫面外斜向階梯移動（8 格、間隔 .2）；螢幕 DONE | stepped(8) | （無標籤）| Next: OUTPUT, a separate pilot network. / Scroll down. EZNest works on its own. |

- **節省計數器風格**：右上「ROLL USED」＝10 個方塊（OUTPUT 的像素方塊語言）。10 格＝列排長度；nesting 後隨長度旗標減少（此例 8 格亮、2 格灰）。**沒有單位、沒有百分比、沒有「省 N」**——HoP A-2 禁止無量測來源的數字。方塊數由旗標的實際位置推導（不是寫死）。圖下固定一行「Illustration with synthetic shapes. Not a measurement.」。（`Ln/Lb=0.79` 只在 `build/parts.json` 裡當幾何參數，**不顯示**。）
- **橋接到 OUTPUT 段**：最後一幕的方塊離開板子，字幕「Next: OUTPUT, a separate pilot network.」；頁面上 OUTPUT 段在 FAQ 前，捲過去即銜接。**不呈現成 EZNest 的功能**（CEO 檔：開關關閉）。
- **循環／暫停**：自動播放最多 2 輪（輪間停 1.2 s），之後停在最後一幕，按鈕變 Replay；任何時候有 Pause／Play（HoP A-3：>5 s 要有暫停鈕）。手動模式：Row layout / Nest / Cut lines / Hot folder 四顆「只有下一步可按」，Start over 重置。無閃爍（無 >3 Hz 的明暗交替；最快元素是 8 格階梯的方塊，格間 ≥ 70 ms 且不改變整體亮度）。

## 2. 圖 B：OUTPUT 說明幕（總長 9.0 s）
目的：讓人看懂「OUTPUT 是店與店之間互相送工作、接工作的網路」，同時說清楚**它是獨立的、測試網試辦**。只有合成機器和工作卡，沒有金額字眼（HoP A-7），沒有「N 家店」（A-8）。

| 幕 | 時間 | 動什麼 | 標籤 | 說明字 |
|---|---|---|---|---|
| 0 | 0–0.9 | 靜止：你的店（藍機）、OUTPUT 小方盒（印著 OUTPUT / TEST NET）、附近一間店（赭色機）| YOUR SHOP、NEARBY SHOP | Your shop, a nearby shop, and OUTPUT in between. / A separate pilot network. EZNest works on its own. |
| 1 | 0.9–3.2 | 工作卡落在你的機器托盤（0.7 s expo-out） | YOUR SHOP | A shop receives a job it cannot make today. / Synthetic shapes. Illustration only. |
| 2 | 3.2–6.1 | 3 個 8 單位方塊階梯移動：你的店→OUTPUT；OUTPUT 虛線圈階梯擴散；方塊再往附近的店；附近那台的指示燈轉白 | OUTPUT、NEARBY SHOP→OPEN MACHINE | OUTPUT looks for a nearby shop with an open machine. / Pilot on a test network. No production printing. |
| 3 | 6.1–9.0 | 6.3–7.5 s 工作卡沿拋物線飛到附近那台；7.5–8.5 s 一張紙以 8 格階梯從機器前端出來 | MADE NEARBY | That nearby shop makes it. / Illustration with synthetic shapes. Not a measurement. |

右上固定「NETWORK / TEST NET」。圖外文字（layout 內）：「OUTPUT is currently a pilot on a test network (devnet sandbox). It does not offer production printing.」＋「This version of EZNest does not send anything to OUTPUT.」。

## 3. CSS/SVG vs Lottie（建議）
**建議：引擎直出 SVG（圖 A、B）＋純 CSS（像素方塊動機、按鈕、頁面其他動態）。不用 Lottie。**
- Lottie 無法重現引擎的「真 3D 三色階＋手繪 filter＋可定格的世界座標」；要把整個場景烘成向量動畫，每次改零件或配色都要回 AE 重出，且 filter（feTurbulence）在 lottie-web 的 SVG renderer 支援差。
- Lottie 需要執行庫（約 +60 KB gz）；目前整個圖頁 gzip 約 22 KB（含引擎、14 零件資料）。
- 引擎直出的圖可 `seek(t)`，能產出 reduced-motion 與 no-JS 的靜態分鏡（同一份場景函式，零漂移）。
- 代價：每幀重畫整個 SVG（見 §4）。若日後需要更省電，退路是把圖 A 錄成 MP4/WebM（`seek` 逐幀截圖），而不是換成 Lottie。

## 4. 效能預算（量測值，Chromium headless，本機；Eng 上線前要用真機重量）
| 項目 | 預算 | 量測（`build/test_fig.py`） |
|---|---|---|
| 圖頁檔案 | ≤ 80 KB 原始／≤ 30 KB gz／單檔、無外部請求（字型除外） | `nesting.html` 59.7 KB／gz 21.7 KB；`output-handoff.html` 48.6 KB／gz 18.0 KB（含 core.js 32 KB、零件資料） |
| 字型 | 同源 Archivo.ttf（OFL），無 CDN | 同源相對路徑；Arial 為後備 |
| 幀成本（JS 重建 SVG 字串＋innerHTML） | ≤ 4 ms @1x、≤ 16 ms @4× CPU 降速 | 1.3 ms @1x；5.3 ms @4× |
| 每幀 DOM | ≤ 400 節點、≤ 60 KB 字串 | 259 節點、43.6 KB |
| 播放幀率 | 目標 ~30 fps（自訂 33 ms 迴圈，不是 rAF） | 實測 25 fps @1x、22 fps @4× 降速（迴圈本身 33 ms＋重繪） |
| 離屏／隱藏分頁 | 必須暫停時鐘 | `IntersectionObserver`（25% 可見）＋`document.hidden` 皆暫停（程式內建；**可見性暫停我只驗證了 paused-holds，沒有真的切分頁測**） |
| 首屏 | iframe `loading=lazy`；首屏用單張 WebP 靜態圖（eager、`fetchpriority=high`）→ LCP 不依賴動畫 | 英雄圖 nest 分鏡 WebP；`stills/` 共 18 張 1.8 MB，單張約 60–130 KB |
| 動畫屬性 | 盡量 transform／opacity | **做不到**：引擎每幀重畫 SVG path；因此限 30 fps、離屏暫停、只做兩個圖。頁面其他動態一律 CSS transform/opacity |
| Lighthouse／WebKit | 上線前要跑 | **我沒跑**（Q-3、Q-5 屬 QA／Eng） |

## 5. 手機版（390）
- iframe 滿寬；圖上方是「ROLL USED」與 PARTS；按鈕 2×3 格，每顆 ≥ 44 px 高（實測 179×44）；無橫向捲動（`scrollWidth=390`）。
- 標籤藥丸在 <560 px 放大 1.55 倍（`ezTag`），不然引擎預設約 5.7 px 看不清；仍保持英文短詞（MATERIAL WIDTH、SHORTER、MIN GAP…）。
- 圖框裁切（`viewBox` 水平 11%–97%，垂直 70%）去掉空白，圖更大；頁面在 ≤520 時 iframe 高 540–560。
- 說明字固定在圖下方（`#ezcap`，14 px），不靠標籤傳達。
- 目前手機上圖內零件仍偏小（圖寬 ~350 px、零件 ~12 px）。若創辦人要更大，選項：手機只取圖的「捲筒＋板材」局部（裁切），或改豎向構圖（要重畫）。→ 開放決定。

## 6. prefers-reduced-motion 計畫
- 圖頁：偵測 `matchMedia('(prefers-reduced-motion: reduce)')`（或 `?rm=1`）→ **不自動播放**；Play 按鈕仍在；Row layout／Nest／Cut lines／Hot folder 按鈕**直接跳到該幕結束狀態**（`ezPlayTo` 立即設 t=E[i]），不補間；計數器靜態；CSS 規則與 OUTPUT 站相同：`*{animation:none!important;transition:none!important}`，並關掉引擎的 `.bump`。
- 頁面（`layout/layout.css`）：`@media (prefers-reduced-motion:reduce){.live{display:none}.stills{display:grid}}`——整段改顯示**4 張靜態分鏡＋每張一行字幕**（圖 A、圖 B 各一組），資訊完整、不靠動畫。
- 實測：reduced-motion 的新 context，`?autoplay=1` 之後 t 仍為 0；按 1 → t=4.4；按 2 → t=8.1（`test_fig.py` 的 `rm_*`）。

## 7. 無 JS 備援
- 頁面：`<noscript><style>.live{display:none!important}.stills{display:grid!important}</style></noscript>`，顯示同一組 4 張靜態分鏡與字幕；英雄圖本來就是 `<img>`。
- 圖頁（直接開）：`<noscript>` 一行說明「周圍頁面有每一步的靜態圖」。
- 靜態分鏡由同一份場景函式用 `?t=` 產生（`build/stills.py`），所以和動畫不會不一致。

## 8. 測試紀錄（Playwright，Chromium）
- 圖 A 定格：t = 0.4、1.5、3、3.6、5.5、7、7.6、9、9.2、9.4、11、12.6、12.9、13.6 @1440×760；@390×844：3、7、9.2、11；`data-errors` 空、SVG 內無 `NaN`、無 console error。截圖在 `prototype/shots/`。
- 圖 B 定格：t = 0.5、2、4.2、5.8、7、8.8 @1440；靜態分鏡 `prototype/stills/`（桌機 1.5×、手機 2×）。
- 手動步驟：Row layout → Nest → Cut lines → Hot folder → 各自的 t 與「只有下一步可按」遮罩正確（`after1..after4`）；Play → Pause 後 t 保持（`paused_holds: true`）。
- 觸控目標：6 顆按鈕 179×44 @390；`layout` 掃過：沒有 <43 px 的 `a.ez-btn / summary / a.l`；`scrollWidth` 在 1440 與 390 都等於視窗寬。
- 已知限制：沒有實機 Safari／iOS 測試（標「未驗證」）。
