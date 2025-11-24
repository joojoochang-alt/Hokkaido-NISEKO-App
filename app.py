import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# ==========================================
# 1. 系統配置與日系美學 CSS
# ==========================================
st.set_page_config(
    page_title="Hokkaido Trip Dec 2025",
    page_icon="❄️",
    layout="centered"
)

# 定義日系配色 (源自您提供的 HTML)
JP_BG = "#FDFCF8"      # 背景米白
JP_ACCENT = "#C4A484"  # 重點色 (奶茶色)
JP_DARK = "#464646"    # 深灰文字
JP_BEIGE = "#EBE5D9"   # 淺米裝飾

st.markdown(f"""
    <style>
    /* 全站背景與字體 */
    .stApp {{
        background-color: {JP_BG};
    }}
    h1, h2, h3, p, div, span, label {{
        color: {JP_DARK} !important;
        font-family: "Noto Sans TC", "Hiragino Kaku Gothic ProN", "Microsoft JhengHei", sans-serif;
    }}
    
    /* 隱藏預設選單，讓介面更乾淨 */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    /* 卡片式設計 (仿造 HTML 的 .line-card) */
    .css-card {{
        background-color: #FFFFFF;
        border: 1px solid {JP_BEIGE};
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
        margin-bottom: 15px;
    }}
    
    /* 分頁 Tabs 樣式優化 */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background-color: transparent;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 45px;
        background-color: #F0EEE5;
        border-radius: 8px 8px 0px 0px;
        color: {JP_DARK};
        font-weight: bold;
        font-size: 14px;
        border: none;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: #FFFFFF;
        border-top: 3px solid {JP_ACCENT};
        color: {JP_ACCENT} !important;
    }}
    
    /* 按鈕樣式 */
    .stButton > button {{
        background-color: {JP_ACCENT};
        color: white !important;
        border-radius: 20px;
        border: none;
        padding: 5px 20px;
        font-weight: bold;
    }}
    .stButton > button:hover {{
        background-color: #b08d6f;
    }}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. 數據中心 (移植自 HTML 的 JS Data)
# ==========================================
TRIP_DATA = {
    "flight": {
        "outbound": {"code": "TR892", "time": "12:30 - 17:20", "route": "TPE (T1) ➔ CTS", "note": "酷航直飛"},
        "inbound": {"code": "TR893", "time": "18:40 - 22:15", "route": "CTS ➔ TPE (T1)", "note": "16:40 需櫃檯報到"}
    },
    "days": [
        {
            "date": "12/08 (一)", "loc": "札幌 (Sapporo)", "hotel": "JR-EAST HOTEL METS", 
            "weather_loc": {"lat": 43.0618, "lon": 141.3545},
            "schedule": [
                {"time": "17:20", "title": "航班抵達 CTS", "desc": "出關後往 B1 搭乘 JR"},
                {"time": "18:15", "title": "JR 快速 Airport 號", "desc": "前往札幌站 (40mins)"},
                {"time": "19:45", "title": "Check-in: JR-EAST METS", "desc": "札幌站北口，交通超方便"},
                {"time": "20:15", "title": "晚餐：Suage+ 湯咖哩", "desc": "知床雞野菜湯咖哩必點！"},
                {"time": "22:30", "title": "夜間咖啡：ESPRESSO D WORKS", "desc": "營業至24:00，適合飯後甜點"}
            ]
        },
        {
            "date": "12/09 (二)", "loc": "移動日 (Sapporo ➔ Niseko)", "hotel": "Park Hyatt Niseko", 
            "weather_loc": {"lat": 42.8048, "lon": 140.6874},
            "schedule": [
                {"time": "11:30", "title": "午餐：Hakodate Uni Murakami", "desc": "日本生命大樓 B1，頂級海膽丼"},
                {"time": "15:00", "title": "JR 移動 / 包車", "desc": "前往俱知安/二世谷"},
                {"time": "18:00", "title": "Check-in: Park Hyatt", "desc": "二世谷頂級奢華酒店 (Hanazono)"},
                {"time": "19:00", "title": "飯店晚餐", "desc": "Molière Montagne 或 壽司"}
            ]
        },
        {
            "date": "12/10 (三)", "loc": "二世谷 (Niseko)", "hotel": "Park Hyatt Niseko", 
            "weather_loc": {"lat": 42.8048, "lon": 140.6874},
            "schedule": [
                {"time": "09:00", "title": "全日滑雪 (Ski-in/out)", "desc": "Hanazono 粉雪天堂"},
                {"time": "12:00", "title": "午餐：Hanazono EDGE", "desc": "必點蟹肉拉麵、炸豬排咖哩"},
                {"time": "16:00", "title": "Après-ski 小酌", "desc": "滑雪後的 Happy Hour"},
                {"time": "18:00", "title": "Hirafu 晚餐", "desc": "搭 Shuttle Bus 前往比羅夫鬧區"}
            ]
        },
        {
            "date": "12/11 (四)", "loc": "二世谷 (Niseko)", "hotel": "Park Hyatt Niseko", 
            "weather_loc": {"lat": 42.8048, "lon": 140.6874},
            "schedule": [
                {"time": "09:00", "title": "Morning Ski", "desc": "把握最後滑雪時光"},
                {"time": "13:00", "title": "午餐：Teuchi-Soba Ichimura", "desc": "人氣手工蕎麥麵 (鴨肉蕎麥麵)"},
                {"time": "14:30", "title": "Hirafu 逛街散策", "desc": "Rhythm Japan 裝備店、特色咖啡"},
                {"time": "18:00", "title": "晚餐：China Kitchen", "desc": "飯店內招牌中餐廳，必吃北京烤鴨"}
            ]
        },
        {
            "date": "12/12 (五)", "loc": "返程 (CTS Airport)", "hotel": "Sweet Home", 
            "weather_loc": {"lat": 42.7875, "lon": 141.6816}, # 機場座標
            "schedule": [
                {"time": "09:20", "title": "巴士出發 (Lobby)", "desc": "直達新千歲機場 (約3.5hr)"},
                {"time": "13:00", "title": "午餐：拉麵道場", "desc": "一幻 (蝦湯) 或 白樺山莊"},
                {"time": "13:45", "title": "最後掃貨 (2F 伴手禮)", "desc": "北菓樓泡芙、六花亭、ROYCE"},
                {"time": "18:40", "title": "TR893 起飛", "desc": "Bye Bye Hokkaido!"}
            ]
        }
    ]
}

# 預設行李清單 (移植自 HTML)
DEFAULT_PACKING = {
    "必帶證件": ["護照", "VJW QR Code (截圖)", "機票截圖", "日幣現金 (5-10萬)"],
    "滑雪裝備": ["雪襪 (厚長襪 2-3雙)", "防水手套", "脖圍/面罩", "防摔褲 (護具)"],
    "衣物保暖": ["發熱衣 (Extra Warm)", "防風外套", "毛帽/耳罩", "休閒服 (飯店內穿)"],
    "3C 與藥品": ["網卡/漫遊已開通", "行動電源", "感冒藥/止痛藥", "痠痛貼布", "保濕乳液"]
}

# ==========================================
# 3. 邏輯函數 (Weather & Currency)
# ==========================================
def get_weather(lat, lon):
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&timezone=Asia%2FTokyo"
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            return resp.json()['current_weather']
    except:
        return None
    return None

# 初始化 Session State (用來記住清單勾選狀態)
if 'packing_checked' not in st.session_state:
    st.session_state.packing_checked = []

# ==========================================
# 4. App 介面開始
# ==========================================

# --- Header ---
col1, col2 = st.columns([3, 1])
with col1:
    st.title("Hokkaido Trip")
    st.caption("December 2025 | Sapporo & Niseko")
with col2:
    # 這裡顯示目前選定地點的天氣 (預設顯示札幌)
    w_data = get_weather(43.0618, 141.3545)
    if w_data:
        st.metric("札幌", f"{w_data['temperature']}°C")
    else:
        st.metric("札幌", "--°C")

st.write("") # Spacer

# --- Tabs ---
tab_overview, tab_days, tab_packing, tab_tools = st.tabs(["✈️ 總覽", "📅 行程", "🎒 清單", "🛠️ 工具"])

# --- Tab 1: 總覽 (Overview) ---
with tab_overview:
    # 航班卡片
    st.markdown(f"""
    <div class="css-card">
        <h3 style="border-bottom: 2px solid {JP_BEIGE}; padding-bottom: 10px; margin-bottom: 15px;">✈️ Flight Info</h3>
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
            <div>
                <span style="background:#eee; padding:2px 6px; border-radius:4px; font-size:12px;">去程</span>
                <strong>{TRIP_DATA['flight']['outbound']['code']}</strong>
            </div>
            <div>{TRIP_DATA['flight']['outbound']['time']}</div>
        </div>
        <div style="color:gray; font-size:13px; margin-bottom: 15px;">{TRIP_DATA['flight']['outbound']['route']}</div>
        
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
            <div>
                <span style="background:#eee; padding:2px 6px; border-radius:4px; font-size:12px;">回程</span>
                <strong>{TRIP_DATA['flight']['inbound']['code']}</strong>
            </div>
            <div>{TRIP_DATA['flight']['inbound']['time']}</div>
        </div>
        <div style="color:gray; font-size:13px;">{TRIP_DATA['flight']['inbound']['route']}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # 重點提示
    st.info("💡 記得填寫 Visit Japan Web！(入境必備)")
    st.success("🏨 重點住宿：Park Hyatt Niseko Hanazono (連泊 3 晚)")

# --- Tab 2: 詳細行程 (Itinerary) ---
with tab_days:
    # 讓使用者選擇日期
    selected_day_idx = st.selectbox("選擇日期", range(len(TRIP_DATA['days'])), format_func=lambda x: TRIP_DATA['days'][x]['date'])
    day_data = TRIP_DATA['days'][selected_day_idx]
    
    # 顯示該地點的即時天氣
    w = get_weather(day_data['weather_loc']['lat'], day_data['weather_loc']['lon'])
    weather_text = f"{w['temperature']}°C" if w else "Loading..."
    
    st.markdown(f"### {day_data['loc']} <span style='font-size:14px; color:gray; background:white; padding:4px 8px; border-radius:10px; border:1px solid #ddd'>☁️ 現時 {weather_text}</span>", unsafe_allow_html=True)
    st.caption(f"🏨 住宿：{day_data['hotel']}")
    
    st.write("---")
    
    # 時間軸呈現
    for item in day_data['schedule']:
        with st.container():
            c1, c2 = st.columns([1, 4])
            with c1:
                st.markdown(f"**{item['time']}**")
            with c2:
                # 仿造 HTML 的卡片樣式
                st.markdown(f"""
                <div style="background:white; padding:10px 15px; border-radius:8px; border-left: 4px solid {JP_ACCENT}; box-shadow: 0 1px 3px rgba(0,0,0,0.1); margin-bottom:10px;">
                    <div style="font-weight:bold; font-size:15px;">{item['title']}</div>
                    <div style="font-size:13px; color:#666; margin-top:4px;">{item['desc']}</div>
                </div>
                """, unsafe_allow_html=True)

# --- Tab 3: 行李清單 (Packing) ---
with tab_packing:
    st.subheader("🎒 出發前 Check")
    
    # 這裡使用 expander 讓分類收合更整潔
    for category, items in DEFAULT_PACKING.items():
        with st.expander(category, expanded=True):
            for item in items:
                # 建立唯一的 key 避免衝突
                key = f"{category}_{item}"
                # 檢查是否已勾選
                checked = st.checkbox(item, key=key)

# --- Tab 4: 實用工具 (Tools) ---
with tab_tools:
    st.subheader("💰 匯率計算機")
    rate = st.number_input("目前匯率 (1 TWD = ? JPY)", value=4.6, step=0.1)
    
    c1, c2 = st.columns(2)
    with c1:
        jpy = st.number_input("日幣 JPY", min_value=0, step=1000)
        st.metric("約合台幣", f"${int(jpy/rate)}")
    with c2:
        twd = st.number_input("台幣 TWD", min_value=0, step=100)
        st.metric("約合日幣", f"¥{int(twd*rate)}")
        
    st.write("---")
    st.subheader("🎫 票券暫存 (模擬)")
    st.caption("您可以把電子票券截圖放在手機相簿，這裡僅作示意。")
    st.markdown(f"""
    <div class="css-card" style="text-align:center; color:#aaa;">
        <div style="font-size:40px;">🎫</div>
        <div>Booking / JR Pass QR Code</div>
    </div>
    """, unsafe_allow_html=True)