import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import StringIO

st.set_page_config(
    page_title="速報PL ダッシュボード",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---- カラーパレット ----
COLOR_PRIMARY = "#00A0DC"
COLOR_BG = "#F8FAFB"
COLOR_CARD = "#FFFFFF"
COLOR_TEXT = "#1A1A2E"
COLOR_MUTED = "#6B7280"
COLOR_GREEN = "#10B981"
COLOR_RED = "#EF4444"

OTA_FEE = {
    "楽天トラベル": 0.10,
    "じゃらん": 0.10,
    "一休.com": 0.15,
    "るるぶトラベル": 0.10,
    "Booking.com": 0.15,
    "自社サイト": 0.0,
    "電話/直接": 0.0,
}

SAMPLE_CSV = """チェックイン日,チェックアウト日,泊数,予約経路,部屋タイプ,大人人数,子供人数,宿泊料金,食事料金,その他売上,合計金額,入湯税
2026/04/01,2026/04/02,1,楽天トラベル,和室スタンダード,2,0,20000,8000,0,28000,300
2026/04/01,2026/04/03,2,じゃらん,洋室スタンダード,2,1,35000,12000,0,47000,600
2026/04/02,2026/04/04,2,一休.com,和室デラックス,2,0,50000,16000,2000,68000,600
2026/04/03,2026/04/04,1,自社サイト,洋室スタンダード,2,0,22000,8000,0,30000,300
2026/04/04,2026/04/07,3,電話/直接,スイートルーム,2,0,90000,24000,5000,119000,900
2026/04/05,2026/04/06,1,楽天トラベル,和室スタンダード,2,2,24000,12000,0,36000,600
2026/04/07,2026/04/09,2,じゃらん,和室デラックス,4,0,60000,24000,0,84000,1200
2026/04/08,2026/04/09,1,一休.com,洋室デラックス,2,0,35000,8000,1000,44000,300
2026/04/10,2026/04/12,2,楽天トラベル,和室スタンダード,2,0,36000,16000,0,52000,600
2026/04/12,2026/04/13,1,自社サイト,スイートルーム,2,0,45000,8000,3000,56000,300
2026/04/14,2026/04/15,1,電話/直接,和室スタンダード,2,1,21000,10000,0,31000,450
2026/04/15,2026/04/17,2,じゃらん,洋室スタンダード,2,0,36000,16000,0,52000,600
2026/04/18,2026/04/19,1,楽天トラベル,和室デラックス,2,0,28000,8000,0,36000,300
2026/04/20,2026/04/22,2,一休.com,和室スタンダード,2,0,40000,16000,2000,58000,600
2026/04/25,2026/04/26,1,自社サイト,洋室デラックス,2,0,30000,8000,0,38000,300
2026/05/01,2026/05/02,1,楽天トラベル,和室スタンダード,2,0,22000,8000,0,30000,300
2026/05/02,2026/05/04,2,じゃらん,和室デラックス,2,0,46000,16000,0,62000,600
2026/05/03,2026/05/05,2,楽天トラベル,洋室スタンダード,4,0,56000,24000,0,80000,1200
2026/05/03,2026/05/06,3,楽天トラベル,和室デラックス,2,2,75000,30000,0,105000,1800
2026/05/04,2026/05/05,1,一休.com,スイートルーム,2,0,48000,8000,2000,58000,300
2026/05/04,2026/05/06,2,じゃらん,洋室スタンダード,2,0,44000,16000,0,60000,600
2026/05/04,2026/05/05,1,一休.com,和室スタンダード,2,0,24000,8000,0,32000,300
2026/05/05,2026/05/07,2,電話/直接,和室スタンダード,2,2,42000,16000,0,58000,1200
2026/05/08,2026/05/09,1,自社サイト,洋室デラックス,2,0,32000,8000,1000,41000,300
2026/05/10,2026/05/12,2,じゃらん,和室スタンダード,2,0,38000,16000,0,54000,600
2026/05/12,2026/05/13,1,楽天トラベル,和室デラックス,2,0,30000,8000,0,38000,300
2026/05/15,2026/05/16,1,一休.com,洋室スタンダード,2,0,26000,8000,0,34000,300
2026/05/18,2026/05/20,2,楽天トラベル,スイートルーム,2,0,96000,16000,5000,117000,600
2026/05/22,2026/05/23,1,自社サイト,和室スタンダード,2,0,20000,8000,0,28000,300
2026/05/25,2026/05/26,1,電話/直接,洋室デラックス,2,0,28000,8000,0,36000,300
"""


@st.cache_data
def load_default_data():
    df = pd.read_csv(StringIO(SAMPLE_CSV))
    df["チェックイン日"] = pd.to_datetime(df["チェックイン日"])
    df["年月"] = df["チェックイン日"].dt.to_period("M")
    df["OTA手数料"] = df.apply(
        lambda r: r["合計金額"] * OTA_FEE.get(r["予約経路"], 0), axis=1
    )
    df["純売上"] = df["合計金額"] - df["OTA手数料"]
    return df


def load_uploaded_data(file):
    df = pd.read_csv(file)
    df["チェックイン日"] = pd.to_datetime(df["チェックイン日"])
    df["年月"] = df["チェックイン日"].dt.to_period("M")
    df["OTA手数料"] = df.apply(
        lambda r: r["合計金額"] * OTA_FEE.get(r["予約経路"], 0), axis=1
    )
    df["純売上"] = df["合計金額"] - df["OTA手数料"]
    return df


def fmt_yen(v):
    return f"¥{int(v):,}"


def delta_str(curr, prev):
    if prev == 0:
        return "―"
    r = (curr - prev) / prev * 100
    sign = "+" if r >= 0 else ""
    return f"{sign}{r:.1f}%"


def delta_color(curr, prev):
    if prev == 0:
        return COLOR_MUTED
    return COLOR_GREEN if curr >= prev else COLOR_RED


def kpi_card(label, value, delta_label="", delta_val="", delta_col=COLOR_MUTED):
    arrow = "▲" if "+" in str(delta_val) else ("▼" if delta_val and delta_val != "―" and "-" in str(delta_val) else "")
    delta_html = f'<span style="color:{delta_col};font-size:13px;">{arrow} {delta_val}</span>' if delta_val else ""
    st.markdown(
        f"""
        <div style="background:{COLOR_CARD};border-radius:12px;padding:20px 24px;
                    border:1px solid #E5E7EB;box-shadow:0 1px 4px rgba(0,0,0,0.06);">
          <div style="color:{COLOR_MUTED};font-size:12px;font-weight:600;letter-spacing:.05em;margin-bottom:6px;">{label}</div>
          <div style="color:{COLOR_TEXT};font-size:26px;font-weight:700;line-height:1.2;">{value}</div>
          <div style="margin-top:6px;">{delta_html}&nbsp;<span style="color:{COLOR_MUTED};font-size:12px;">{delta_label}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---- サイドバー ----
with st.sidebar:
    st.image(
        "https://via.placeholder.com/200x50/00A0DC/FFFFFF?text=R%26M+Resort",
        use_container_width=True,
    )
    st.markdown("---")
    hotel = st.selectbox("ホテル選択", ["赤倉観光ホテル", "伊豆施設A", "伊豆施設B"])
    st.markdown("---")

    uploaded = st.file_uploader("PMSデータをアップロード（CSV）", type="csv")
    if uploaded:
        df_all = load_uploaded_data(uploaded)
        st.success("データを読み込みました")
    else:
        df_all = load_default_data()
        st.info("デモデータを表示中")

    months = sorted(df_all["年月"].unique(), reverse=True)
    month_labels = [str(m) for m in months]
    selected_label = st.selectbox("集計月", month_labels, index=0)
    selected_month = months[month_labels.index(selected_label)]

    st.markdown("---")
    st.markdown(
        f'<div style="color:{COLOR_MUTED};font-size:11px;">データ件数: {len(df_all)} 件</div>',
        unsafe_allow_html=True,
    )

# ---- データ絞り込み ----
df_cur = df_all[df_all["年月"] == selected_month]

prev_months = sorted([m for m in df_all["年月"].unique() if m < selected_month], reverse=True)
df_prev = df_all[df_all["年月"] == prev_months[0]] if prev_months else pd.DataFrame()

cur_m_str = str(selected_month)
prev_m_str = str(prev_months[0]) if prev_months else "前月"

# ---- 集計 ----
def agg(df):
    if df.empty:
        return {k: 0 for k in ["宿泊料金", "食事料金", "その他売上", "合計金額", "OTA手数料", "純売上", "大人人数", "入湯税", "件数"]}
    return {
        "宿泊料金": df["宿泊料金"].sum(),
        "食事料金": df["食事料金"].sum(),
        "その他売上": df["その他売上"].sum(),
        "合計金額": df["合計金額"].sum(),
        "OTA手数料": df["OTA手数料"].sum(),
        "純売上": df["純売上"].sum(),
        "大人人数": df["大人人数"].sum(),
        "入湯税": df["入湯税"].sum(),
        "件数": len(df),
    }

c = agg(df_cur)
p = agg(df_prev)

# ---- メインヘッダー ----
st.markdown(
    f"""
    <div style="display:flex;align-items:center;gap:16px;margin-bottom:8px;">
      <div style="background:{COLOR_PRIMARY};width:5px;height:36px;border-radius:3px;"></div>
      <div>
        <div style="color:{COLOR_TEXT};font-size:22px;font-weight:700;">{hotel} ／ 速報PL</div>
        <div style="color:{COLOR_MUTED};font-size:13px;">{cur_m_str} ｜ デモデータ使用中</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown("---")

# ---- KPIカード ----
c1, c2, c3, c4 = st.columns(4)
with c1:
    kpi_card(
        "売上合計（当月）",
        fmt_yen(c["合計金額"]),
        f"前月比（{prev_m_str}）",
        delta_str(c["合計金額"], p["合計金額"]),
        delta_color(c["合計金額"], p["合計金額"]),
    )
with c2:
    kpi_card(
        "純売上（OTA手数料控除後）",
        fmt_yen(c["純売上"]),
        f"前月比",
        delta_str(c["純売上"], p["純売上"]),
        delta_color(c["純売上"], p["純売上"]),
    )
with c3:
    kpi_card(
        "OTA手数料",
        fmt_yen(c["OTA手数料"]),
        "売上に対する比率",
        f"{c['OTA手数料']/c['合計金額']*100:.1f}%" if c["合計金額"] else "―",
        COLOR_MUTED,
    )
with c4:
    avg_unit = c["合計金額"] / c["件数"] if c["件数"] else 0
    p_avg = p["合計金額"] / p["件数"] if p["件数"] else 0
    kpi_card(
        "宿泊組数 ／ 平均単価",
        f"{c['件数']} 組",
        f"平均 {fmt_yen(avg_unit)}",
        delta_str(avg_unit, p_avg),
        delta_color(avg_unit, p_avg),
    )

st.markdown("<br>", unsafe_allow_html=True)

# ---- 速報PL表 ----
col_left, col_right = st.columns([1, 1], gap="large")

with col_left:
    st.markdown(
        f'<div style="font-size:15px;font-weight:700;color:{COLOR_TEXT};margin-bottom:12px;">📊 速報PL</div>',
        unsafe_allow_html=True,
    )
    pl_rows = [
        ("宿泊売上", c["宿泊料金"], p["宿泊料金"]),
        ("食事売上", c["食事料金"], p["食事料金"]),
        ("その他売上", c["その他売上"], p["その他売上"]),
        ("━ 売上合計", c["合計金額"], p["合計金額"]),
        ("", None, None),
        ("楽天トラベル 手数料", *[df["OTA手数料"][df["予約経路"]=="楽天トラベル"].sum() for df in [df_cur, df_prev]]),
        ("じゃらん 手数料", *[df["OTA手数料"][df["予約経路"]=="じゃらん"].sum() for df in [df_cur, df_prev]]),
        ("一休.com 手数料", *[df["OTA手数料"][df["予約経路"]=="一休.com"].sum() for df in [df_cur, df_prev]]),
        ("━ OTA手数料合計", c["OTA手数料"], p["OTA手数料"]),
        ("", None, None),
        ("▶ 純売上", c["純売上"], p["純売上"]),
    ]

    rows = []
    for label, cur_v, prev_v in pl_rows:
        if cur_v is None:
            rows.append({"項目": "", cur_m_str: "", prev_m_str: "", "前月比": ""})
        else:
            is_total = label.startswith("━") or label.startswith("▶")
            rows.append({
                "項目": label,
                cur_m_str: fmt_yen(cur_v),
                prev_m_str: fmt_yen(prev_v) if prev_v is not None else "―",
                "前月比": delta_str(cur_v, prev_v) if prev_v else "―",
            })

    df_pl = pd.DataFrame(rows)

    def highlight_total(row):
        if row["項目"].startswith("━") or row["項目"].startswith("▶"):
            return [f"background-color:#EFF9FF;font-weight:700;" for _ in row]
        return ["" for _ in row]

    st.dataframe(
        df_pl.style.apply(highlight_total, axis=1),
        use_container_width=True,
        hide_index=True,
        height=420,
    )

# ---- OTA別売上グラフ ----
with col_right:
    st.markdown(
        f'<div style="font-size:15px;font-weight:700;color:{COLOR_TEXT};margin-bottom:12px;">📈 経路別売上（当月）</div>',
        unsafe_allow_html=True,
    )
    if not df_cur.empty:
        ota_df = df_cur.groupby("予約経路")["合計金額"].sum().reset_index()
        ota_df = ota_df.sort_values("合計金額", ascending=True)
        fig_bar = px.bar(
            ota_df,
            x="合計金額",
            y="予約経路",
            orientation="h",
            color_discrete_sequence=[COLOR_PRIMARY],
            text="合計金額",
        )
        fig_bar.update_traces(
            texttemplate="¥%{text:,.0f}",
            textposition="outside",
        )
        fig_bar.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white",
            margin=dict(l=10, r=80, t=10, b=10),
            xaxis=dict(showgrid=True, gridcolor="#F3F4F6", title=""),
            yaxis=dict(title=""),
            showlegend=False,
            height=380,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ---- 月次トレンドグラフ ----
st.markdown(
    f'<div style="font-size:15px;font-weight:700;color:{COLOR_TEXT};margin-bottom:12px;">📉 月次売上トレンド</div>',
    unsafe_allow_html=True,
)
trend = df_all.groupby("年月").agg(
    売上合計=("合計金額", "sum"),
    純売上=("純売上", "sum"),
    OTA手数料=("OTA手数料", "sum"),
).reset_index()
trend["月"] = trend["年月"].astype(str)

fig_trend = go.Figure()
fig_trend.add_trace(go.Bar(
    x=trend["月"], y=trend["売上合計"],
    name="売上合計", marker_color=COLOR_PRIMARY, opacity=0.7,
))
fig_trend.add_trace(go.Scatter(
    x=trend["月"], y=trend["純売上"],
    name="純売上（手数料控除後）", mode="lines+markers",
    line=dict(color=COLOR_GREEN, width=2.5),
    marker=dict(size=7),
))
fig_trend.update_layout(
    paper_bgcolor="white",
    plot_bgcolor="white",
    margin=dict(l=10, r=10, t=10, b=10),
    xaxis=dict(showgrid=False, title=""),
    yaxis=dict(showgrid=True, gridcolor="#F3F4F6", title="円"),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    height=280,
    barmode="overlay",
)
st.plotly_chart(fig_trend, use_container_width=True)

# ---- フッター ----
st.markdown("---")
st.markdown(
    f'<div style="color:{COLOR_MUTED};font-size:11px;text-align:center;">'
    f'PMSデータ（Assist）のCSVをアップロードすると自動で集計が更新されます。'
    f'マネーフォワード連携・自動CSV取得は正式版で対応予定。'
    f'</div>',
    unsafe_allow_html=True,
)
