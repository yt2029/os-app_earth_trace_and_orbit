#!/usr/bin/env python3
"""
軌道力学計算モジュール使用例

このスクリプトは orbital_mechanics.py の使用方法を示します。
独立して軌道計算を実行し、結果をプロット・分析できます。

Author: orbit society tools jp
License: MIT
"""

import numpy as np
import matplotlib.pyplot as plt
from orbital_mechanics import create_orbital_mechanics, calculate_orbital_velocity
import json


def example_1_iss_orbit():
    """例1: ISSの軌道を計算・可視化"""
    print("=== 例1: ISS軌道の計算 ===")
    
    # 軌道力学計算インスタンスを作成
    calc = create_orbital_mechanics()
    
    # ISS軌道要素
    iss_elements = {
        'semi_major_axis_km': 6793.0,
        'eccentricity': 0.0006,
        'inclination_deg': 51.6,
        'right_ascension_of_ascending_node_deg': 0.0,
        'argument_of_periapsis_deg': 0.0,
        'true_anomaly_deg': 0.0
    }
    
    # 軌道パラメータを計算
    orbital_params = calc.calculate_orbital_parameters(iss_elements)
    print(f"近地点高度: {orbital_params['altitude_perigee_km']:.1f} km")
    print(f"遠地点高度: {orbital_params['altitude_apogee_km']:.1f} km")
    print(f"軌道周期: {orbital_params['period_minutes']:.1f} 分")
    
    # 初期状態ベクトルを計算
    initial_state = calc.orbital_elements_to_state_vector(iss_elements)
    print(f"初期位置: [{initial_state[0]:.1f}, {initial_state[1]:.1f}, {initial_state[2]:.1f}] km")
    print(f"初期速度: [{initial_state[3]:.3f}, {initial_state[4]:.3f}, {initial_state[5]:.3f}] km/s")
    
    # 1日間の軌道を計算
    times, states = calc.propagate_orbit(
        initial_state=initial_state,
        duration_hours=24.0,
        time_step_minutes=5.0,
        j2_perturbation=True
    )
    
    positions = states[:, :3]
    velocities = states[:, 3:]
    
    # 地表軌跡を計算
    lats, lons = calc.calculate_ground_track(times, positions)
    
    print(f"計算完了: {len(times)} データポイント")
    print(f"地表軌跡範囲: 緯度 {np.min(lats):.1f}° ~ {np.max(lats):.1f}°")
    print(f"          経度 {np.min(lons):.1f}° ~ {np.max(lons):.1f}°")
    print()
    
    return times, states, lats, lons


def example_2_qzs_orbit():
    """例2: 準天頂軌道（QZS）の8の字軌道を計算"""
    print("=== 例2: 準天頂軌道（QZS）の計算 ===")
    
    calc = create_orbital_mechanics()
    
    # QZS軌道要素（みちびき衛星）
    qzs_elements = {
        'semi_major_axis_km': 42164.170,
        'eccentricity': 0.075,
        'inclination_deg': 41.0,
        'right_ascension_of_ascending_node_deg': 274.0,
        'argument_of_periapsis_deg': 270.0,
        'true_anomaly_deg': 180.0
    }
    
    # 軌道パラメータを計算
    orbital_params = calc.calculate_orbital_parameters(qzs_elements)
    print(f"近地点高度: {orbital_params['altitude_perigee_km']:.1f} km")
    print(f"遠地点高度: {orbital_params['altitude_apogee_km']:.1f} km")
    print(f"軌道周期: {orbital_params['period_hours']:.2f} 時間")
    
    # 初期状態ベクトルを計算
    initial_state = calc.orbital_elements_to_state_vector(qzs_elements)
    
    # 24時間（恒星日同期）の軌道を計算
    times, states = calc.propagate_orbit(
        initial_state=initial_state,
        duration_hours=24.0,
        time_step_minutes=10.0,
        j2_perturbation=False  # 理想的な8の字のため
    )
    
    positions = states[:, :3]
    
    # 地表軌跡を計算（日本上空に中心）
    lats, lons = calc.calculate_ground_track(times, positions, longitude_offset_deg=135)
    
    print(f"8の字軌道計算完了: {len(times)} データポイント")
    print(f"日本付近の地表軌跡: 緯度 {np.min(lats):.1f}° ~ {np.max(lats):.1f}°")
    print(f"                  経度 {np.min(lons):.1f}° ~ {np.max(lons):.1f}°")
    print()
    
    return times, states, lats, lons


def example_3_orbit_comparison():
    """例3: 異なる軌道タイプの比較分析"""
    print("=== 例3: 軌道タイプ比較 ===")
    
    calc = create_orbital_mechanics()
    
    # 複数の軌道タイプを定義
    orbits = {
        'LEO (ISS)': {
            'semi_major_axis_km': 6793.0,
            'eccentricity': 0.0006,
            'inclination_deg': 51.6,
            'right_ascension_of_ascending_node_deg': 0.0,
            'argument_of_periapsis_deg': 0.0,
            'true_anomaly_deg': 0.0
        },
        'Sun-Sync': {
            'semi_major_axis_km': 7178.0,
            'eccentricity': 0.001,
            'inclination_deg': 98.2,
            'right_ascension_of_ascending_node_deg': 0.0,
            'argument_of_periapsis_deg': 0.0,
            'true_anomaly_deg': 0.0
        },
        'GEO': {
            'semi_major_axis_km': 42164.170,
            'eccentricity': 0.0,
            'inclination_deg': 0.0,
            'right_ascension_of_ascending_node_deg': 0.0,
            'argument_of_periapsis_deg': 0.0,
            'true_anomaly_deg': 0.0
        }
    }
    
    print(f"{'軌道':<10} {'近地点[km]':<12} {'遠地点[km]':<12} {'周期[h]':<10} {'速度[km/s]':<12}")
    print("-" * 65)
    
    for name, elements in orbits.items():
        params = calc.calculate_orbital_parameters(elements)
        
        # 近地点での軌道速度を計算
        perigee_distance = elements['semi_major_axis_km'] * (1 - elements['eccentricity'])
        velocity = calculate_orbital_velocity(elements['semi_major_axis_km'], perigee_distance)
        
        print(f"{name:<10} {params['altitude_perigee_km']:<12.1f} "
              f"{params['altitude_apogee_km']:<12.1f} "
              f"{params['period_hours']:<10.2f} "
              f"{velocity:<12.3f}")
    
    print()


def example_4_parameter_file():
    """例4: パラメータファイルからの軌道計算"""
    print("=== 例4: パラメータファイルからの軌道計算 ===")
    
    try:
        # parameter_default.json から設定を読み込み
        with open('parameter_default.json', 'r', encoding='utf-8') as f:
            params = json.load(f)
        
        calc = create_orbital_mechanics(params['constants'])
        
        # プリセット軌道を処理
        for preset_name, preset_elements in params['preset_orbits'].items():
            if 'semi_major_axis_km' in preset_elements:
                print(f"\n--- {preset_elements['name']} ---")
                orbital_params = calc.calculate_orbital_parameters(preset_elements)
                print(f"説明: {preset_elements.get('description', 'N/A')}")
                print(f"高度: {orbital_params['altitude_perigee_km']:.1f} - {orbital_params['altitude_apogee_km']:.1f} km")
                print(f"周期: {orbital_params['period_hours']:.2f} 時間")
        
    except FileNotFoundError:
        print("parameter_default.json ファイルが見つかりません")
    
    print()


def plot_ground_tracks(times_list, lats_list, lons_list, labels):
    """地表軌跡をプロット"""
    plt.figure(figsize=(12, 6))
    
    for i, (times, lats, lons, label) in enumerate(zip(times_list, lats_list, lons_list, labels)):
        # 時間に基づく色分け
        colors = plt.cm.viridis(np.linspace(0, 1, len(lats)))
        plt.scatter(lons, lats, c=colors, s=1, label=label, alpha=0.7)
    
    plt.xlabel('経度 [度]')
    plt.ylabel('緯度 [度]')
    plt.title('地表軌跡比較')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.xlim(-180, 180)
    plt.ylim(-90, 90)
    
    # 日本の位置を表示
    plt.plot(135, 35, 'ro', markersize=8, label='日本')
    plt.legend()
    
    plt.tight_layout()
    plt.show()


def main():
    """メイン実行関数"""
    print("軌道力学計算モジュール使用例\n")
    print("="*50)
    
    # 例1: ISS軌道
    iss_times, iss_states, iss_lats, iss_lons = example_1_iss_orbit()
    
    # 例2: QZS軌道
    qzs_times, qzs_states, qzs_lats, qzs_lons = example_2_qzs_orbit()
    
    # 例3: 軌道比較
    example_3_orbit_comparison()
    
    # 例4: パラメータファイル
    example_4_parameter_file()
    
    print("="*50)
    print("全ての例が完了しました。")
    
    # オプション: matplotlibが利用可能な場合はプロット
    try:
        plot_ground_tracks(
            [iss_times, qzs_times],
            [iss_lats, qzs_lats], 
            [iss_lons, qzs_lons],
            ['ISS', 'QZS']
        )
    except ImportError:
        print("matplotlib が利用できないため、プロットをスキップします。")


if __name__ == "__main__":
    main()