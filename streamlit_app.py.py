
import os
import streamlit as st
import pandas as pd

st.set_page_config(page_title="NBA 2K26 Badge Helper v3", page_icon="🏀", layout="wide")

# Fixed game attribute order
ATTRIBUTE_ORDER = [
    "Close Shot",
    "Driving Layup",
    "Driving Dunk",
    "Standing Dunk",
    "Post Control",
    "Mid-Range Shot",
    "Three-Point Shot",
    "Free Throw",
    "Pass Accuracy",
    "Ball Handle",
    "Speed With Ball",
    "Interior Defense",
    "Perimeter Defense",
    "Steal",
    "Block",
    "Offensive Rebound",
    "Defensive Rebound",
    "Speed",
    "Agility",
    "Strength",
    "Vertical",
]
TIER_COLUMNS = ["Bronze", "Silver", "Gold", "HoF", "Legend"]

st.title("🏀 NBA 2K26 Badge Helper v3")
st.write("此版本修正：**側欄手動輸入固定顯示全部能力（0–99，整數）**，避免有的能力不在 CSV 就不顯示的問題。")

with st.expander("CSV 格式需求", expanded=False):
    st.markdown(
        "- 必填欄位：`badge, attribute, Bronze, Silver, Gold, HoF, Legend`\n"
        "- 可選欄位：`MinHeight, MaxHeight`\n"
        "- 每列代表『徽章 × 對應能力』的門檻數值（達到該等級所需能力）。"
    )

# ----------------------- Load thresholds -----------------------
st.sidebar.header("Step 1 — 載入徽章門檻 CSV")
uploaded_csv = st.sidebar.file_uploader("上傳 CSV", type=["csv"])
local_csv_path = st.sidebar.text_input("（可選）讀取同資料夾中的 CSV 檔名", "nba2k26_badge_thresholds_full.csv")

thresholds_df = None
if uploaded_csv is not None:
    try:
        thresholds_df = pd.read_csv(uploaded_csv)
        st.sidebar.success("已載入上傳的 CSV")
    except Exception as e:
        st.sidebar.error(f"讀取上傳 CSV 失敗：{e}")
elif local_csv_path and os.path.exists(local_csv_path):
    try:
        thresholds_df = pd.read_csv(local_csv_path)
        st.sidebar.success(f"已從本地載入：{local_csv_path}")
    except Exception as e:
        st.sidebar.error(f"讀取本地 CSV 失敗：{e}")

def normalize_thresholds(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["badge", "attribute"] + TIER_COLUMNS
    for c in cols:
        if c not in df.columns:
            df[c] = None
    for c in TIER_COLUMNS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    keep = cols + [c for c in ["MinHeight", "MaxHeight"] if c in df.columns]
    return df[keep]

if thresholds_df is None or thresholds_df.empty:
    st.info("請先上傳或載入 **徽章門檻 CSV**。載入後即可在側欄依固定順序輸入能力值。")
    st.stop()

thresholds_df = normalize_thresholds(thresholds_df)

# ----------------------- Abilities input -----------------------
st.sidebar.header("Step 2 — 依固定順序輸入能力值")
abilities_file = st.sidebar.file_uploader("（可選）上傳能力值 CSV（兩欄：attribute,value）", type=["csv"], key="abilities_csv")
abilities = {}

# Prefill from uploaded abilities CSV if provided
if abilities_file is not None:
    try:
        df_abilities = pd.read_csv(abilities_file)
        for _, row in df_abilities.iterrows():
            try:
                abilities[str(row["attribute"])] = int(float(row["value"]))
            except Exception:
                pass
        st.sidebar.success("已載入能力值 CSV")
    except Exception as e:
        st.sidebar.error(f"讀取能力值 CSV 失敗：{e}")

# Always show ALL attributes in fixed order (0–99 integers)
GROUPS = {
    "Finishing": ATTRIBUTE_ORDER[0:5],
    "Shooting": ATTRIBUTE_ORDER[5:8],
    "Playmaking": ATTRIBUTE_ORDER[8:11],
    "Defense / Rebound": ATTRIBUTE_ORDER[11:17],
    "Physicals": ATTRIBUTE_ORDER[17:21],
}
for g_title, attrs in GROUPS.items():
    st.sidebar.markdown(f"**{g_title}**")
    for attr in attrs:
        default_val = int(abilities.get(attr, 0))
        abilities[attr] = st.sidebar.number_input(attr, min_value=0, max_value=99, step=1, value=default_val, format="%d")

# Optional height
st.sidebar.header("（可選）身高限制檢查")
user_height_text = st.sidebar.text_input("身高（例如 6'3 或 5'9；可留空）", "")

def _to_inches(txt: str):
    if not txt:
        return None
    try:
        t = txt.strip().lower().replace('"','')
        if "'" in t:
            feet, rest = t.split("'")
            feet = int(feet)
            inches = int(rest) if rest else 0
            return feet * 12 + inches
        return float(t)
    except Exception:
        return None

user_height_in = _to_inches(user_height_text)

# ----------------------- Compute -----------------------
def eval_badge_row(row: pd.Series, value: float):
    tiers = [(t, row.get(t)) for t in TIER_COLUMNS if pd.notna(row.get(t))]
    tiers_sorted = sorted(tiers, key=lambda x: x[1])
    current_tier = "None"
    next_tier = None
    shortfall = None
    if value is None:
        return current_tier, next_tier, None, None
    for t, thr in tiers_sorted:
        if value >= thr:
            current_tier = t
    for t, thr in tiers_sorted:
        if value < thr:
            next_tier = t
            shortfall = max(0, thr - value)
            break
    if next_tier is None and current_tier != "None":
        next_tier = "-"
        shortfall = 0.0
    return current_tier, next_tier, shortfall, dict(tiers_sorted)

def height_ok(row: pd.Series, user_h_in: float):
    if user_h_in is None:
        return True, ""
    def parse_lim(x):
        if pd.isna(x): return None
        return _to_inches(str(x))
    mn = parse_lim(row.get("MinHeight"))
    mx = parse_lim(row.get("MaxHeight"))
    if mn is not None and user_h_in < mn: return False, "Below MinHeight"
    if mx is not None and user_h_in > mx: return False, "Above MaxHeight"
    return True, ""

rows = []
for _, r in thresholds_df.iterrows():
    attr = r["attribute"]
    val = float(abilities.get(attr)) if attr in abilities else None
    current_tier, next_tier, shortfall, next_thr_map = eval_badge_row(r, val)
    needed_for_next = None
    if next_tier not in (None, "-", "None"):
        needed_for_next = next_thr_map.get(next_tier)
    ok, note = height_ok(r, user_height_in)
    rows.append({
        "badge": r["badge"],
        "attribute": attr,
        "your_value": int(val) if val is not None else "",
        "current_tier": current_tier if ok else "Height Locked",
        "next_tier": next_tier if next_tier else "",
        "needed_for_next": int(needed_for_next) if isinstance(needed_for_next, (int,float)) else "",
        "shortfall_to_next": int(shortfall) if isinstance(shortfall, (int,float)) else "",
        "height_check": "OK" if ok else note,
    })
res_df = pd.DataFrame(rows)

# ----------------------- View -----------------------
c1, c2, c3 = st.columns([2,1,1])
with c1:
    query = st.text_input("搜尋徽章或能力（關鍵字）", "")
with c2:
    only_progress = st.checkbox("只看尚未到頂的徽章", value=False)
with c3:
    sort_by = st.selectbox("排序", ["依短缺值（由小到大）", "依徽章名稱（A→Z）"])

view = res_df.copy()
if query.strip():
    q = query.lower()
    view = view[view["badge"].str.lower().str.contains(q) | view["attribute"].str.lower().str.contains(q)]
if only_progress:
    view = view[view["next_tier"].notna() & (view["next_tier"] != "-")]
if sort_by == "依短缺值（由小到大）":
    tmp = pd.to_numeric(view["shortfall_to_next"], errors="coerce")
    view = view.assign(_short=tmp.fillna(1e9)).sort_values(by=["_short","badge","attribute"]).drop(columns=["_short"])
else:
    view = view.sort_values(by=["badge","attribute"])

st.subheader("結果 / Results")
st.dataframe(view, use_container_width=True)

st.download_button(
    label="下載結果為 CSV",
    data=view.to_csv(index=False).encode("utf-8-sig"),
    file_name="badge_results.csv",
    mime="text/csv",
)

st.caption("v3：固定顯示全部能力（0–99整數），並維持身高檢查與 CSV 上傳功能。")
