# Colorfigures 動畫研究（已確認的參照物）
日期 2026-10-27 ｜ 作者 DESIGN ｜ 狀態：draft，給 CEO／創辦人／HoP／Eng ｜ 不列候選：創辦人 14:31 已確認就是這個。

## 1. 參照物（已確認）
- **Colorfigures**，作者 April Zhu。頁面 <https://april-zhu.com/colorfigures>（我今天用 curl 確認回 HTTP 200）；範例 <https://april-zhu.com/colorfigures-demo>。
- 本機副本：`/home/box/skill-assets/colorfigures/`（`SKILL.md`、`core.js`、`LICENSE`、`README.md`、`build.py`）。我把 `core.js`、`LICENSE`、upstream README、upstream build 複製到 `vendor/colorfigures/`；**`core.js` 與 skill 原檔 md5 相同，沒有改過一個字**。
- 它是 Claude skill：一句話描述一個日常物件，輸出**單一自足 HTML**（引擎 + 該物件的場景函式），帶可操作按鈕。我們直接用它的引擎，不是只借風格。

## 2. 技術（我讀過 `core.js` 與 `SKILL.md`，並實際跑過）
| 面向 | 做法 | 對 EZNest 的意義 |
|---|---|---|
| 投影 | 固定等角視角：x 朝觀者右下、y 朝觀者左下、z 向上；螢幕座標 `P=((x−y)cos30, (x+y)sin30 − z)` | 板材、捲筒、零件都用同一組世界座標，零件沿「板子長度」移動＝世界座標 x 的線性內插，不需要手算螢幕位置 |
| 著色 | 每個材質 3 個色階 l/m/d（亮／中／暗），整面平塗，無漸層；`matOf(hex)` 以 `mix(hex,#000,.16/.42)` 產生 m、d | 我們的色票只要給 l；m、d 由引擎公式產生（tokens 的 `--fig-*-m/d` 已按此公式算出，標 inferred） |
| 線條 | 外輪廓粗墨線（`hullInk`），內部細線；描邊寬度以 `INK_K` 隨縮放補償 | 手機縮小後線寬仍一致 |
| 陰影 | 平塗投影（`castShadow`），預設藍，我們換成 `#DCE1DD` | 與 output 站的 wash／line 色一致，不用藍色影子 |
| 手繪感 | SVG filter：`feTurbulence`+`feDisplacementMap`（`#hand`），強度預設 2.4，頁面上有滑桿 | 這是風格的靈魂；成本在每幀重繪（見 `nesting-animation-script.md` 的效能預算） |
| 標籤 | `tag()` 藥丸標籤（8.6 單位字）、`tx/txY` 貼在物件面上的字（只限英文字母數字） | 全英文；手機上 8.6 單位字約 5.7px，所以我寫了 `ezTag`（<560px 放大 1.55 倍） |
| 互動 | `mountFigure({scene(st,m), buttons, stats, …})`；場景字串每幀以 innerHTML 重畫；按鈕是「下一步才可按」 | 正好對應 HoP A-3：每幕一行說明＋可暫停；步驟按鈕＝reduced-motion 時的靜態分鏡切換 |
| 限制 | `mountFigure` 會**取代整個 `document.body`**，圖不能直接嵌進別的頁面 | **用 iframe 嵌入**（OUTPUT 站自己的伴隨圖也這樣做）；`?embed=1` 隱藏標題與控制 |

## 3. 授權與歸屬（已讀 `LICENSE` 檔）
- **MIT License**，三行著作權：
  1. Copyright (c) 2026 April Zhu（Colorfigures：色彩、手繪風格、3D 道具、模板、範例）
  2. Copyright (c) 2026 April Zhu（iso-glow，Colorfigures 的前身）
  3. Copyright (c) 2026 Tolga Cohce（iso-figure，iso-glow 的前身）
- MIT 要求：**所有副本或重要部分都附上著作權聲明與授權全文**。我們做到：
  - `vendor/colorfigures/LICENSE`（原檔）與 `layout/LICENSE-colorfigures.txt`（頁面連結用）；
  - 每個建出的圖頁（`prototype/*.html`）開頭有 HTML 註解，寫明 Built with Colorfigures、三行著作權、MIT；
  - 頁尾（`layout/index.html`）寫出「Animations built with Colorfigures, april-zhu.com/colorfigures. MIT License.」＋三行著作權＋授權全文連結；
  - 引擎自己的嵌入頁尾「Made with Colorfigures ↗」在 iframe 裡**保留**（`credit` 沒有關掉）。
  - README 同樣帶這段歸屬。
- 未來的 repo 要同樣放 `LICENSE-colorfigures`（或 `THIRD_PARTY_LICENSES`）；HoP A-9 要求的「頁面存在歸屬文字」＝上面頁尾那一行。
- **未驗證／風險：** 我只讀了 skill 副本裡的 `LICENSE`，沒有逐檔追 upstream 倉庫的每個提交；MIT 的涵蓋範圍（程式碼、範例）以該檔為準。**我不是律師；** 若創辦人要商用放行，建議再請人確認一次，這是標準 MIT 但「演示圖像」是否另有限制，LICENSE 檔沒寫。

## 4. 與 output.jeezlabs.io 動態語彙的關係
OUTPUT 站的動態是**階梯式像素動作**（`steps(4/8/12/16)`、`step-end`）、8px 藍色方塊傳輸動機、expo-out `cubic-bezier(.16,1,.3,1)`、`ease-in-out` 3.6s 往返、`linear` 滾輪、6s 交換循環，以及 reduced-motion 規則 `*{animation:none!important;transition:none!important}`（均取自 `raw/` 的現場 CSS）。對接方式：
- **大動作**（零件跳躍、標記滑動）：引擎＋expo-out 的四次方緩出（`ezOut`）。
- **小動作**（切割線描線、計數方塊、OUTPUT 橋接）：用 `ezQuant` 把進度量化成 8 格，做出和 OUTPUT 同樣的「跳格」感。
- **計數器**：10 格方塊＝OUTPUT 的像素方塊語言，沒有數字單位、沒有百分比。
- **橋接**：3 個 8 單位藍方塊朝畫面外階梯移動，等於 OUTPUT 站的「檔案傳輸」動機。

## 5. 信心與未決
- 信心：技術描述 **高**（讀過原碼、實跑）；授權文字 **高**（讀過原檔）；upstream 網頁 200 **高**；法律解釋 **中**（見上）。
- 未決（創辦人／HoP）：(a) 用引擎（現在這樣）還是只借風格——我已用引擎，因為創辦人 14:31 指示；若改成只借風格，要重寫全部場景成自己的 SVG；(b) 頁尾歸屬放哪、字多長（現在是一行小字＋全文連結）；(c) 上線前請人確認 MIT 的範圍。
