import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json
import pandas as pd
import math
from PIL import Image
import os
from orbital_mechanics import OrbitalMechanics, create_orbital_mechanics

# ページ設定
favicon_path = "favicon.ico"
if os.path.exists(favicon_path):
    st.set_page_config(
        page_title="Earth Trace and Orbit - orbit society tools jp",
        page_icon=favicon_path,
        layout="wide",
        initial_sidebar_state="expanded"
    )
else:
    st.set_page_config(
        page_title="Earth Trace and Orbit - orbit society tools jp",
        page_icon="🛰️",
        layout="wide",
        initial_sidebar_state="expanded"
    )

# 軌道計算は orbital_mechanics.py モジュールを使用

def load_parameters(uploaded_file=None):
    """パラメータファイルを読み込む"""
    if uploaded_file is not None:
        params = json.loads(uploaded_file.getvalue().decode('utf-8'))
    else:
        # デフォルトファイルを読み込み
        with open('parameter_default.json', 'r', encoding='utf-8') as f:
            params = json.load(f)
    return params

def create_earth_visualization():
    """地球の3D可視化を作成"""
    # 地球表面のメッシュ作成
    theta = np.linspace(0, 2*np.pi, 50)
    phi = np.linspace(0, np.pi, 50)
    theta_mesh, phi_mesh = np.meshgrid(theta, phi)
    
    earth_radius = 6371.0
    x = earth_radius * np.sin(phi_mesh) * np.cos(theta_mesh)
    y = earth_radius * np.sin(phi_mesh) * np.sin(theta_mesh)
    z = earth_radius * np.cos(phi_mesh)
    
    earth_trace = go.Surface(
        x=x, y=y, z=z,
        colorscale='Blues',
        showscale=False,
        name='Earth',
        lighting=dict(
            ambient=0.4,
            diffuse=0.5,
            specular=0.1,
            roughness=0.5
        ),
        lightposition=dict(x=1000, y=1000, z=5)
    )
    
    return earth_trace

def create_orbit_visualization(positions, ground_track_lats, ground_track_lons, params):
    """軌道の可視化を作成"""
    fig = go.Figure()
    
    # 地球を追加
    earth_trace = create_earth_visualization()
    fig.add_trace(earth_trace)
    
    # 地軸を追加（北極から南極への線）
    earth_radius = 6371.0
    axis_extension = 2.0  # 地球半径の2倍まで延長
    
    axis_trace = go.Scatter3d(
        x=[0, 0],
        y=[0, 0],
        z=[-earth_radius * axis_extension, earth_radius * axis_extension],
        mode='lines',
        line=dict(color='gray', width=2),
        name='地軸',
        hovertemplate='<b>地軸</b><br>北極-南極<extra></extra>'
    )
    fig.add_trace(axis_trace)
    
    # 赤道面を追加（オプション - 薄い円盤として）
    theta_eq = np.linspace(0, 2*np.pi, 100)
    x_eq = earth_radius * 1.05 * np.cos(theta_eq)
    y_eq = earth_radius * 1.05 * np.sin(theta_eq)
    z_eq = np.zeros_like(theta_eq)
    
    equator_trace = go.Scatter3d(
        x=x_eq,
        y=y_eq,
        z=z_eq,
        mode='lines',
        line=dict(color='lightgray', width=1),
        name='赤道面',
        showlegend=False,
        hoverinfo='skip'
    )
    fig.add_trace(equator_trace)
    
    # 3D軌道を追加
    if params['visualization_settings']['show_orbit_3d']:
        orbit_trace = go.Scatter3d(
            x=positions[:, 0],
            y=positions[:, 1],
            z=positions[:, 2],
            mode='lines',
            line=dict(color='red', width=params['visualization_settings']['orbit_line_width']),
            name='軌道',
            hovertemplate='<b>軌道位置</b><br>X: %{x:.1f} km<br>Y: %{y:.1f} km<br>Z: %{z:.1f} km<extra></extra>'
        )
        fig.add_trace(orbit_trace)
    
    # 初期位置マーカー
    fig.add_trace(go.Scatter3d(
        x=[positions[0, 0]],
        y=[positions[0, 1]],
        z=[positions[0, 2]],
        mode='markers',
        marker=dict(color='yellow', size=4),
        name='初期位置'
    ))
    
    # 現在位置マーカー（最後の位置）
    fig.add_trace(go.Scatter3d(
        x=[positions[-1, 0]],
        y=[positions[-1, 1]],
        z=[positions[-1, 2]],
        mode='markers',
        marker=dict(color='orange', size=4),
        name='最終位置'
    ))
    
    # レイアウト設定
    max_range = max(np.max(np.abs(positions)) * 1.1, 15000)
    
    fig.update_layout(
        title="Earth Trace and Orbit - 3D Visualization",
        scene=dict(
            xaxis=dict(range=[-max_range, max_range], title="X (km)"),
            yaxis=dict(range=[-max_range, max_range], title="Y (km)"),
            zaxis=dict(range=[-max_range, max_range], title="Z (km)"),
            aspectmode='cube'
        ),
        height=400,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5
        )
    )
    
    return fig

def create_ground_track_visualization(lats, lons):
    """地表軌跡の可視化を作成"""
    fig = go.Figure()
    
    # 世界地図を追加
    fig.add_trace(go.Scattergeo(
        lon=lons,
        lat=lats,
        mode='lines',
        line=dict(color='red', width=2),
        name='地表軌跡'
    ))
    
    # 初期位置と最終位置のマーカー
    fig.add_trace(go.Scattergeo(
        lon=[lons[0]],
        lat=[lats[0]],
        mode='markers',
        marker=dict(color='green', size=10, symbol='circle'),
        name='開始地点'
    ))
    
    fig.add_trace(go.Scattergeo(
        lon=[lons[-1]],
        lat=[lats[-1]],
        mode='markers',
        marker=dict(color='orange', size=10, symbol='square'),
        name='終了地点'
    ))
    
    fig.update_layout(
        title="Ground Track - 地表軌跡",
        geo=dict(
            projection_type='natural earth',
            showland=True,
            landcolor='lightgray',
            showocean=True,
            oceancolor='lightblue'
        ),
        height=400,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.1,
            xanchor="center",
            x=0.5
        )
    )
    
    return fig

def sidebar_content(params):
    """サイドバーのコンテンツ"""
    # ロゴの表示（センタリング）
    if os.path.exists('logo.png'):
        logo = Image.open('logo.png')
        # ロゴをセンタリング
        col1, col2, col3 = st.sidebar.columns([1, 2, 1])
        with col2:
            st.image(logo, width=200)
        # Visitボタンをセンタリング
        st.sidebar.markdown(
            "<div style='text-align: center;'>"
            "<a href='https://orbit-society.jp' target='_blank'>"
            "<img src='https://img.shields.io/badge/Visit-orbit%20society%20tools%20jp-blue' alt='orbit society tools jp' />"
            "</a>"
            "</div>", 
            unsafe_allow_html=True
        )
    
    st.sidebar.markdown("---")
    
    # ツールの説明
    st.sidebar.markdown("## 🛰️ Earth Trace and Orbit")
    st.sidebar.markdown("""
    **このツールの機能:**
    • 宇宙機の地球周り軌道を3次元で可視化
    • 地表軌跡（アーストレース）をマップ上に表示
    • パラメータを変更して様々な軌道を体験
    """)
    
    st.sidebar.markdown("---")
    
    # 入力ファイル情報
    st.sidebar.markdown("## 📁 設定ファイル")
    st.sidebar.info("現在の設定: parameter_default.json")
    
    # ファイルアップロード機能
    uploaded_file = st.sidebar.file_uploader(
        "カスタム設定をアップロード",
        type=['json'],
        help="独自のパラメータファイルをアップロードできます"
    )
    
    st.sidebar.markdown("---")
    
    # 関連資料
    st.sidebar.markdown("## 📚 参考資料")
    st.sidebar.markdown("""
    **参考文献:**
    • 宇宙ステーション入門 第2版
    """)
    
    return uploaded_file

def parameter_tab(params):
    """パラメータタブのコンテンツ（超コンパクト1行構成）"""
    
    # 全てを1行に配置（6カラム構成）
    col1, col2, col3, col4, col5, col6 = st.columns([1.5, 1, 1, 1, 1, 1])
    
    with col1:
        # プリセット軌道選択
        preset_options = ['カスタム'] + list(params['preset_orbits'].keys())
        preset_names = ['カスタム'] + [params['preset_orbits'][key]['name'] for key in params['preset_orbits']]
        
        selected_preset = st.selectbox(
            "🛰️ プリセット",
            options=preset_options,
            format_func=lambda x: dict(zip(preset_options, preset_names))[x]
        )
        
        if selected_preset != 'カスタム':
            preset_data = params['preset_orbits'][selected_preset]
            st.caption(f"{preset_data['name']}")
            
            # プリセット値を設定
            semi_major_axis_default = preset_data['semi_major_axis_km']
            eccentricity_default = preset_data['eccentricity']
            inclination_default = preset_data['inclination_deg']
            raan_default = preset_data.get('right_ascension_of_ascending_node_deg', params['orbital_elements']['right_ascension_of_ascending_node_deg'])
            arg_periapsis_default = preset_data.get('argument_of_periapsis_deg', params['orbital_elements']['argument_of_periapsis_deg'])
            true_anomaly_default = preset_data.get('true_anomaly_deg', params['orbital_elements']['true_anomaly_deg'])
        else:
            # カスタム値
            semi_major_axis_default = params['orbital_elements']['semi_major_axis_km']
            eccentricity_default = params['orbital_elements']['eccentricity']
            inclination_default = params['orbital_elements']['inclination_deg']
            raan_default = params['orbital_elements']['right_ascension_of_ascending_node_deg']
            arg_periapsis_default = params['orbital_elements']['argument_of_periapsis_deg']
            true_anomaly_default = params['orbital_elements']['true_anomaly_deg']
    
    with col2:
        semi_major_axis = st.number_input(
            "半径(km)", min_value=6400.0, max_value=100000.0,
            value=float(semi_major_axis_default), step=100.0
        )
        eccentricity = st.number_input(
            "離心率", min_value=0.0, max_value=0.9,
            value=float(eccentricity_default), step=0.01, format="%.3f"
        )
    
    with col3:
        inclination = st.number_input(
            "傾斜角(°)", min_value=0.0, max_value=180.0,
            value=float(inclination_default), step=1.0
        )
        raan = st.number_input(
            "昇交点(°)", min_value=0.0, max_value=360.0,
            value=float(raan_default), step=10.0
        )
    
    with col4:
        arg_periapsis = st.number_input(
            "近地点(°)", min_value=0.0, max_value=360.0,
            value=float(arg_periapsis_default), step=10.0
        )
        true_anomaly = st.number_input(
            "真近点(°)", min_value=0.0, max_value=360.0,
            value=float(true_anomaly_default), step=10.0
        )
    
    with col5:
        # QZS選択時は24時間以上を推奨、J2摂動OFF推奨
        default_duration = params['simulation_parameters']['simulation_duration_hours']
        default_j2 = params['simulation_parameters']['j2_perturbation']
        if selected_preset == 'qzs':
            default_duration = max(24.0, default_duration)
            default_j2 = False
        
        duration = st.number_input(
            "期間(h)", min_value=0.1, max_value=168.0,
            value=float(default_duration), step=1.0
        )
        time_step = st.number_input(
            "ステップ(m)", min_value=0.1, max_value=60.0,
            value=float(params['simulation_parameters']['time_step_minutes']), step=1.0
        )
    
    with col6:
        show_orbit_3d = st.checkbox("3D軌道", value=params['visualization_settings']['show_orbit_3d'])
        show_ground_track = st.checkbox("地表軌跡", value=params['visualization_settings']['show_ground_track'])
        j2_perturbation = st.checkbox("J2摂動", value=default_j2)
        
        orbit_line_width = st.select_slider(
            "線の太さ", options=[1, 2, 3, 4, 5],
            value=params['visualization_settings']['orbit_line_width']
        )
    
    # 更新されたパラメータを返す
    updated_params = params.copy()
    updated_params['orbital_elements'].update({
        'semi_major_axis_km': semi_major_axis,
        'eccentricity': eccentricity,
        'inclination_deg': inclination,
        'right_ascension_of_ascending_node_deg': raan,
        'argument_of_periapsis_deg': arg_periapsis,
        'true_anomaly_deg': true_anomaly
    })
    updated_params['simulation_parameters'].update({
        'simulation_duration_hours': duration,
        'time_step_minutes': time_step,
        'j2_perturbation': j2_perturbation
    })
    updated_params['visualization_settings'].update({
        'show_orbit_3d': show_orbit_3d,
        'show_ground_track': show_ground_track,
        'orbit_line_width': orbit_line_width
    })
    # プリセット名を保持
    updated_params['preset_name'] = selected_preset
    
    
    return updated_params

def parameter_export_section(updated_params):
    """パラメータのエクスポート機能を画面最下部に配置"""
    st.markdown("---")
    with st.expander("📥 パラメータの保存・エクスポート"):
        col_export1, col_export2 = st.columns([3, 1])
        
        with col_export1:
            export_filename = st.text_input(
                "保存ファイル名", value="my_orbit_parameters.json"
            )
        
        with col_export2:
            st.markdown("<br>", unsafe_allow_html=True)
            st.download_button(
                label="💾 ダウンロード",
                data=json.dumps(updated_params, indent=2, ensure_ascii=False),
                file_name=export_filename,
                mime="application/json"
            )

def main():
    """メイン関数"""
    st.title("🛰️ Earth Trace and Orbit")
    st.markdown("**宇宙機軌道可視化ツール - orbit society tools jp**")
    
    # サイドバー
    params = load_parameters()
    uploaded_file = sidebar_content(params)
    
    # アップロードされたファイルがあれば読み込み
    if uploaded_file is not None:
        params = load_parameters(uploaded_file)
        st.sidebar.success("カスタム設定ファイルが読み込まれました！")
    
    # タブの作成
    tab1, tab2 = st.tabs(["📊 可視化", "📖 技術説明"])
    
    with tab2:
        # 軌道要素の説明
        st.subheader("🛰️ 軌道要素 (Keplerian Elements)")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **基本要素**
            
            - **軌道長半径 (a)**: 楕円軌道の長軸の半分、軌道の大きさを決定
            - **離心率 (e)**: 軌道の楕円の程度 (0=円, <1=楕円, 1=放物線)
            - **軌道傾斜角 (i)**: 軌道面と赤道面のなす角 (0°=赤道軌道, 90°=極軌道)
            """)
            
        with col2:
            st.markdown("""
            **軌道の向き**
            
            - **昇交点赤経 (Ω)**: 昇交点の経度位置
            - **近地点引数 (ω)**: 昇交点から近地点までの角度
            - **真近点角 (ν)**: 近地点から衛星現在位置までの角度
            """)
        
        st.divider()
        
        # 座標系の説明
        st.subheader("📐 座標系")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **地心慣性座標系 (ECI)**
            - 原点: 地球中心
            - X軸: 春分点方向
            - Y軸: X軸から90°東
            - Z軸: 北極方向
            - 特徴: 恒星に対して固定
            """)
            
        with col2:
            st.markdown("""
            **地心地固座標系 (ECEF)**
            - 原点: 地球中心
            - 地球と一緒に回転
            - 地表軌跡の計算で使用
            - GMST変換でECIから変換
            """)
        
        st.divider()
        
        # 計算手法の説明
        st.subheader("🔬 計算手法")
        
        with st.expander("軌道伝播 (Orbit Propagation)"):
            st.markdown("""
            **数値積分による軌道計算**
            
            1. **初期状態**: 軌道要素から位置・速度ベクトルに変換
            2. **運動方程式**: ニュートンの運動法則 F = ma
            3. **摂動力**: J2摂動（地球の扁平性による影響）
            4. **積分手法**: Runge-Kutta法（dopri5）で高精度計算
            
            ```
            運動方程式: d²r/dt² = -μr/|r|³ + 摂動加速度
            ```
            
            **使用している物理定数**:
            - 地球重力定数 μ = 398,600.4418 km³/s²
            - 地球半径 = 6,371 km
            - J2定数 = 1.08263×10⁻³
            - 地球自転角速度 = 7.29211576×10⁻⁵ rad/s
            """)
        
        with st.expander("地表軌跡計算 (Ground Track)"):
            st.markdown("""
            **ECI座標からECEF座標への変換**
            
            1. **GMST計算**: グリニッジ恒星時の計算
            2. **座標変換**: 地球の自転を考慮した回転変換
            3. **緯度経度変換**: 直交座標から球面座標へ
            
            ```
            GMST = GMST₀ + ωₑ × t
            [X_ECEF]   [cos(GMST)  sin(GMST)  0] [X_ECI]
            [Y_ECEF] = [-sin(GMST) cos(GMST)  0] [Y_ECI]
            [Z_ECEF]   [0          0          1] [Z_ECI]
            ```
            
            **重要**: 恒星日（23h 56m 4s）と太陽日（24h）の違いを考慮
            """)
        
        st.divider()
        
        # プリセット軌道の解説
        st.subheader("🌐 プリセット軌道")
        
        orbit_types = {
            "ISS（国際宇宙ステーション）": {
                "高度": "約408 km",
                "軌道周期": "約93分",
                "用途": "有人宇宙実験、地球観測",
                "特徴": "軌道傾斜角51.6°、大気抵抗の影響あり"
            },
            "太陽同期軌道": {
                "高度": "約800 km",
                "軌道周期": "約100分",
                "用途": "地球観測衛星",
                "特徴": "常に同じ太陽時間で地表通過、軌道傾斜角98.2°"
            },
            "静止軌道（GEO）": {
                "高度": "35,786 km",
                "軌道周期": "24時間（太陽日）",
                "用途": "通信衛星、気象衛星",
                "特徴": "地表から見ると静止、赤道上空"
            },
            "準天頂軌道（QZS）": {
                "高度": "32,000-40,000 km",
                "軌道周期": "23時間56分4秒（恒星日）",
                "用途": "GPS補完、測位サービス",
                "特徴": "日本上空で8の字軌道、高離心率・高傾斜角"
            },
            "極軌道": {
                "高度": "約800 km",
                "軌道周期": "約100分",
                "用途": "気象衛星、偵察衛星",
                "特徴": "地球の極を通過、全地球をカバー"
            }
        }
        
        for orbit_name, details in orbit_types.items():
            with st.expander(f"{orbit_name}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**高度**: {details['高度']}")
                    st.write(f"**軌道周期**: {details['軌道周期']}")
                with col2:
                    st.write(f"**主な用途**: {details['用途']}")
                    st.write(f"**特徴**: {details['特徴']}")
                
                # QZS軌道の特別な説明を追加
                if "準天頂軌道" in orbit_name:
                    st.markdown("---")
                    st.markdown("""
                    **8の字パターンの原理**:
                    1. **軌道傾斜角（41°）** により南北移動
                    2. **離心率（0.075）** により速度変化（近地点で加速、遠地点で減速）
                    3. **恒星日同期** により同じ経度帯を通過
                    4. **特定の軌道配置** により日本上空に長時間滞在
                    
                    **軌道要素の特徴**:
                    - 軌道長半径: 42,164 km（静止軌道と同じ）
                    - 離心率: 0.075（楕円軌道）
                    - 軌道傾斜角: 41°
                    - 近地点引数: 270°（南半球で最も遠い）
                    """)
    
    with tab1:
        # パラメータ設定を最上部に配置（リアルタイム更新用）
        updated_params = parameter_tab(params)
        
        st.markdown("---")
        
        # 軌道計算と可視化をパラメータの後に配置
        temp_calc = create_orbital_mechanics(updated_params['constants'])
        orbital_info = temp_calc.calculate_orbital_parameters(updated_params['orbital_elements'])
        altitude_perigee = orbital_info['altitude_perigee_km']
        altitude_apogee = orbital_info['altitude_apogee_km']
        period_hours = orbital_info['period_hours']
        
        # 計算実行
        with st.spinner('軌道を計算中...'):
            try:
                calc = create_orbital_mechanics(updated_params['constants'])
                initial_state = calc.orbital_elements_to_state_vector(updated_params['orbital_elements'])
                times, states = calc.propagate_orbit(
                    initial_state,
                    updated_params['simulation_parameters']['simulation_duration_hours'],
                    updated_params['simulation_parameters']['time_step_minutes'],
                    updated_params['simulation_parameters']['j2_perturbation']
                )
                
                positions = states[:, :3]
                velocities = states[:, 3:]
                
                longitude_offset = 0
                if 'qzs' in updated_params.get('preset_name', '').lower():
                    longitude_offset = 135
                ground_track_lats, ground_track_lons = calc.calculate_ground_track(times, positions, longitude_offset)
                
                # 3D可視化と地表軌跡を最上部に表示
                show_3d = updated_params['visualization_settings']['show_orbit_3d']
                show_ground = updated_params['visualization_settings']['show_ground_track']
                
                if show_3d and show_ground:
                    col_vis1, col_vis2 = st.columns(2)
                    with col_vis1:
                        fig_3d = create_orbit_visualization(positions, ground_track_lats, ground_track_lons, updated_params)
                        st.plotly_chart(fig_3d, use_container_width=True)
                    with col_vis2:
                        fig_ground = create_ground_track_visualization(ground_track_lats, ground_track_lons)
                        st.plotly_chart(fig_ground, use_container_width=True)
                elif show_3d:
                    fig_3d = create_orbit_visualization(positions, ground_track_lats, ground_track_lons, updated_params)
                    st.plotly_chart(fig_3d, use_container_width=True)
                elif show_ground:
                    fig_ground = create_ground_track_visualization(ground_track_lats, ground_track_lons)
                    st.plotly_chart(fig_ground, use_container_width=True)
                
                # 高度と速度の計算
                altitudes = np.sqrt(np.sum(positions**2, axis=1)) - updated_params['constants']['earth_radius_km']
                speeds = np.sqrt(np.sum(velocities**2, axis=1))
                    
            except Exception as e:
                st.error(f"計算エラーが発生しました: {str(e)}")
                st.info("パラメータを確認して再試行してください。")
                altitudes = None
                speeds = None
        
        st.markdown("---")
        
        # 軌道情報を2行で表示
        if altitudes is not None and speeds is not None:
            # 1行目：基本軌道パラメータ
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("近地点高度", f"{altitude_perigee:.1f} km")
            with col2:
                st.metric("遠地点高度", f"{altitude_apogee:.1f} km")
            with col3:
                st.metric("軌道周期", f"{period_hours:.2f} 時間")
            with col4:
                st.metric("軌道周期（分）", f"{period_hours*60:.1f} 分")
            
            # 2行目：シミュレーション結果
            col5, col6, col7, col8 = st.columns(4)
            with col5:
                st.metric("最低高度", f"{np.min(altitudes):.1f} km")
            with col6:
                st.metric("最高高度", f"{np.max(altitudes):.1f} km")
            with col7:
                st.metric("最低速度", f"{np.min(speeds):.3f} km/s")
            with col8:
                st.metric("最高速度", f"{np.max(speeds):.3f} km/s")
        else:
            # エラー時は基本情報のみ
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("近地点高度", f"{altitude_perigee:.1f} km")
            with col2:
                st.metric("遠地点高度", f"{altitude_apogee:.1f} km")
            with col3:
                st.metric("軌道周期", f"{period_hours:.2f} 時間")
        
        # パラメータのエクスポート機能を最下部に配置
        parameter_export_section(updated_params)

if __name__ == "__main__":
    main()