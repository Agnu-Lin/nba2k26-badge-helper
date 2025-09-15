
# NBA 2K26 Badge Helper (Streamlit)

用 **Streamlit** 製作的 NBA 2K26 徽章查表工具：輸入你的能力值（或上傳 CSV），
再載入徽章門檻表，就能即時顯示：**目前可達成的徽章等級、下一階名稱，以及距離下一階還差多少點**。
並支援（可選）**身高限制檢查**。

> 前端不是靜態網頁，而是以 Python + Streamlit 啟動的小型 Web App。

---

## ✨ 功能 Features
- 固定依照遊戲面板順序輸入 21 個能力值（0–99 整數）。
- 即時計算每個徽章：目前最高等級、下一階、與短缺點數。
- 支援 **身高限制**（MinHeight/MaxHeight）檢查。
- 支援兩種資料來源：
  - 內建/本地的 `data/nba2k26_badge_thresholds_full.csv`
  - 使用者自行上傳的門檻 CSV
- 支援上傳 **能力值 CSV**（兩欄：`attribute,value`）。
- 查詢、排序、僅顯示尚未到頂等篩選工具。
- 匯出結果為 CSV。

---

## 🗂 專案結構 Project Structure
```
nba2k26-badge-helper/
├─ streamlit_app.py                  # 進入點（Streamlit 會跑這個檔案）
├─ data/
│   └─ nba2k26_badge_thresholds_full.csv   # 徽章門檻資料（可自行更新）
├─ requirements.txt                  # 需要的套件
├─ runtime.txt                       # Python 版本（3.12）
├─ .streamlit/
│   └─ config.toml                   # 主題設定（可選）
└─ README.md
```

---

## 🚀 本地執行 Local Run
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```
預設會開啟 `http://localhost:8501`。

---

## ☁️ 部署到 Streamlit Community Cloud
1. 將專案推到 GitHub（public repo）。
2. 進入 <https://streamlit.io/cloud> → **New app**。
3. 選擇你的 repo 與 branch，**entry point** 請填 `streamlit_app.py`。
4. Cloud 會依 `requirements.txt` 自動安裝套件，`runtime.txt` 指定 Python 版本。

> 之後只要 push 新 commit，Cloud 會自動重新部署。

---

## 📄 CSV 格式說明 CSV Formats

### 1) 徽章門檻表 `data/nba2k26_badge_thresholds_full.csv`
**必填欄位：**
- `badge`：徽章名稱（e.g., `Deadeye`）
- `attribute`：對應能力（e.g., `Three-Point Shot`）
- `Bronze, Silver, Gold, HoF, Legend`：達到該等級所需的能力值（數字）

**可選欄位：**
- `MinHeight, MaxHeight`：身高限制（格式可為 `6'3`、`5'9`）

**範例：**
```csv
badge,attribute,Bronze,Silver,Gold,HoF,Legend,MinHeight,MaxHeight
Deadeye,Three-Point Shot,73,85,92,95,99,5'9,7'4
Limitless Range,Three-Point Shot,83,89,93,96,99,5'9,7'4
```

### 2) 能力值表（可選上傳）
檔名任意，兩欄：`attribute,value`，數值 0–99 整數：
```csv
attribute,value
Close Shot,84
Driving Layup,70
Driving Dunk,58
...
Vertical,62
```

---

## 🔢 固定輸入順序 Attribute Order
```
Close Shot
Driving Layup
Driving Dunk
Standing Dunk
Post Control
Mid-Range Shot
Three-Point Shot
Free Throw
Pass Accuracy
Ball Handle
Speed With Ball
Interior Defense
Perimeter Defense
Steal
Block
Offensive Rebound
Defensive Rebound
Speed
Agility
Strength
Vertical
```

---

## 🧩 主要邏輯 How It Works
- 讀取當前能力值 `value` 與每個徽章對應屬性的門檻（Bronze→Legend）。
- 取得「已達成的最高階級」與「下一個未達成階級」。
- `shortfall_to_next = max(0, threshold_next - value)`。
- 若填了 `MinHeight/MaxHeight`，再進行身高驗證：不符則標示 `Height Locked`。

---

## ❓ 常見問題 FAQ
**Q1. 為什麼側欄能力值是 0–99？**  
A1. 依 2K 的屬性設定，統一以 0–99 整數輸入。若你版本有不同刻度，可自行修改程式或 CSV。

**Q2. 為什麼看不到某些能力的輸入框？**  
A2. v3 已固定顯示全部 21 個能力，不再依賴 CSV。

**Q3. Cloud 部署錯誤找不到檔案？**  
A3. 檢查 `entry point` 是否是 `streamlit_app.py`，以及 `data/*.csv` 的路徑與大小寫。

**Q4. 要怎麼更新門檻數值？**  
A4. 直接修改 `data/nba2k26_badge_thresholds_full.csv`，提交後重新部署即可。

---

## 🗺 Roadmap（可自行裁剪）
- [ ] 新增「多屬性條件」的徽章判斷（若未來版本需要）。
- [ ] 自動抓取官網/資料來源更新門檻（手動檢核）。
- [ ] 多語系介面（繁中 / 英文）。
- [ ] 匯出 PDF 報表。

---

## 📝 License
MIT（可自行更改）。

---

## 🙌 Credits
- Data courtesy: 玩家彙整之 2K26 徽章門檻（請依實際來源補充）。
- Built with [Streamlit](https://streamlit.io/) & [pandas](https://pandas.pydata.org/).
