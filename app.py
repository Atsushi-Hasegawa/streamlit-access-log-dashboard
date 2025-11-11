"""
アクセスログ分析ダッシュボードのStreamlitアプリケーション。
アクセスログをパースし、様々な統計情報を可視化します。
"""
import streamlit as st
import pandas as pd
import altair as alt
from main import analyze_access_log

# Streamlitのキャッシュ機能を使って、ログ分析処理の再実行を防ぐ
@st.cache_data
def load_data():
    """ログを分析し、結果のDataFrameをロードする"""
    df, country_counts, path_counts, daily_counts = analyze_access_log()
    return df, country_counts, path_counts, daily_counts

# --- データ読み込み ---
df, initial_country_counts, initial_path_counts, initial_daily_counts = load_data()

# --- サイドバー (フィルタ) ---
st.sidebar.header("フィルタ")

# 国選択のマルチセレクトボックス
# dfが空でないことを確認してからunique()を呼ぶ
if not df.empty:
    all_countries = ['All'] + sorted(df['country_code'].unique().tolist())
    selected_countries = st.sidebar.multiselect(
        "国を選択",
        options=all_countries,
        default=['All']
    )
else:
    selected_countries = []
    st.sidebar.warning("ログデータがありません。")


# --- フィルタリング処理 ---
if 'All' in selected_countries or not selected_countries:
    filtered_df = df
else:
    filtered_df = df[df['country_code'].isin(selected_countries)]

# フィルタ後のデータで再集計
if not filtered_df.empty:
    country_counts = filtered_df.groupby('country_code').size().reset_index(
        name='access_count').sort_values('access_count', ascending=False)
    path_counts = filtered_df.groupby('path').size().reset_index(
        name='access_count').sort_values('access_count', ascending=False)
    daily_counts = filtered_df.groupby('timestamp').size().reset_index(
        name='access_count').rename(columns={'timestamp': 'date'}).sort_values('date')

    # IPアドレスランキング
    ip_counts = filtered_df.groupby('ip_address').size().reset_index(
        name='access_count').sort_values('access_count', ascending=False)

    def get_ip_version(ip):
        """IPアドレスがIPv4かIPv6かを判定する"""
        return 'IPv6' if ':' in ip else 'IPv4'

    filtered_df['ip_version'] = filtered_df['ip_address'].apply(get_ip_version)
    ip_version_counts = filtered_df['ip_version'].value_counts().reset_index()
    ip_version_counts.columns = ['ip_version', 'count']

    # User Agentランキング
    user_agent_counts = filtered_df.groupby('user_agent').size().reset_index(
        name='access_count').sort_values('access_count', ascending=False)

    # 許可・ブロック数
    action_counts = filtered_df.groupby('action').size().reset_index(
        name='count').sort_values('count', ascending=False)

else:
    # フィルタ結果が空の場合は空のDataFrameを作成
    country_counts = pd.DataFrame(columns=['country_code', 'access_count'])
    path_counts = pd.DataFrame(columns=['path', 'access_count'])
    daily_counts = pd.DataFrame(columns=['date', 'access_count'])
    ip_counts = pd.DataFrame(columns=['ip_address', 'access_count'])
    ip_version_counts = pd.DataFrame(columns=['ip_version', 'count'])
    user_agent_counts = pd.DataFrame(columns=['user_agent', 'access_count'])
    action_counts = pd.DataFrame(columns=['action', 'count'])


# --- Streamlit App (メイン画面) ---
st.set_page_config(layout="wide")
st.title("アクセスログ分析ダッシュボード")

if df.empty:
    st.error("ログデータが見つからないか、分析に失敗しました。`access.log`ファイルを確認してください。")
else:
    # --- サマリー表示 ---
    st.header("サマリー")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("総アクセス数", int(filtered_df.shape[0]))
    col2.metric("ユニーク国数", country_counts.shape[0])
    col3.metric("ユニークパス数", path_counts.shape[0])
    col4.metric("ユニークIP数", ip_counts.shape[0])

    st.divider()

    # --- 時系列グラフ ---
    st.header("日別アクセス数推移")
    if not daily_counts.empty:
        daily_counts = daily_counts.set_index('date')
        st.line_chart(daily_counts)
    else:
        st.warning("選択された期間のデータがありません。")

    st.divider()

    # --- IP関連グラフ ---
    st.header("IPアドレス分析")
    col1, col2 = st.columns([3, 2]) # カラムの幅を調整
    with col1:
        st.subheader("アクセス数ランキング (TOP 20)")
        if not ip_counts.empty:
            st.bar_chart(ip_counts.head(20).set_index('ip_address'))
            st.dataframe(ip_counts, use_container_width=True)
        else:
            st.warning("データがありません。")

    with col2:
        st.subheader("IPv4 / IPv6 比率")
        if not ip_version_counts.empty:
            pie_chart = alt.Chart(ip_version_counts).mark_arc().encode(
                theta=alt.Theta(field="count", type="quantitative"),
                color=alt.Color(field="ip_version", type="nominal", title="IPバージョン")
            ).properties(
                width=300,
                height=300
            )
            st.altair_chart(pie_chart, use_container_width=True)
        else:
            st.warning("データがありません。")

    st.divider()

    # --- User Agent & Action グラフ ---
    st.header("User Agent & アクション分析")
    col1, col2 = st.columns([3, 2]) # カラムの幅を調整
    with col1:
        st.subheader("User Agent別アクセス数 (TOP 20)")
        if not user_agent_counts.empty:
            st.bar_chart(user_agent_counts.head(20).set_index('user_agent'))
            st.dataframe(user_agent_counts, use_container_width=True)
        else:
            st.warning("データがありません。")

    with col2:
        st.subheader("許可 / ブロック比率")
        if not action_counts.empty:
            pie_chart_action = alt.Chart(action_counts).mark_arc().encode(
                theta=alt.Theta(field="count", type="quantitative"),
                color=alt.Color(field="action", type="nominal", title="アクション")
            ).properties(
                width=300,
                height=300
            )
            st.altair_chart(pie_chart_action, use_container_width=True)
        else:
            st.warning("データがありません。")

    st.divider()

    # --- 国別・パス別グラフ ---
    st.header("国・パス別分析")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("国別アクセス数")
        if not country_counts.empty:
            st.bar_chart(country_counts.set_index('country_code'))
            st.dataframe(country_counts, use_container_width=True)
        else:
            st.warning("データがありません。")

    with col2:
        st.subheader("パス別アクセス数")
        if not path_counts.empty:
            st.bar_chart(path_counts.set_index('path'))
            st.dataframe(path_counts, use_container_width=True)
        else:
            st.warning("データがありません。")

# --- チャット機能 (折りたたみ) ---
with st.expander("チャットで質問する"):
    st.info("この機能は現在開発中です。")
