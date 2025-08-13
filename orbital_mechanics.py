"""
軌道力学計算モジュール

このモジュールは人工衛星の軌道計算に関する関数を提供します。
他のプロジェクトでも再利用可能な設計になっています。

主な機能:
- 軌道要素から状態ベクトルへの変換
- 軌道の数値積分による伝播
- 地表軌跡の計算
- 軌道パラメータの計算

Author: orbit society tools jp
License: MIT
"""

import numpy as np
from scipy.integrate import ode
from typing import Tuple, Dict, Optional


class OrbitalMechanics:
    """軌道力学計算を行うクラス"""
    
    # 物理定数（デフォルト値）
    DEFAULT_CONSTANTS = {
        'earth_radius_km': 6371.0,
        'earth_mu_km3_s2': 398600.4418,
        'j2': 1.08263e-3,
        'earth_rotation_rate_rad_s': 7.29211576e-5
    }
    
    def __init__(self, constants: Optional[Dict[str, float]] = None):
        """
        初期化
        
        Args:
            constants: 物理定数の辞書。Noneの場合はデフォルト値を使用
        """
        if constants is None:
            constants = self.DEFAULT_CONSTANTS
            
        self.earth_radius = constants['earth_radius_km']
        self.mu = constants['earth_mu_km3_s2']
        self.j2 = constants['j2']
        self.earth_omega = constants['earth_rotation_rate_rad_s']
    
    def orbital_elements_to_state_vector(self, elements: Dict[str, float]) -> np.ndarray:
        """
        軌道要素から状態ベクトル（位置・速度）を計算
        
        Args:
            elements: 軌道要素の辞書
                - semi_major_axis_km: 軌道長半径 [km]
                - eccentricity: 離心率 [-]
                - inclination_deg: 軌道傾斜角 [度]
                - right_ascension_of_ascending_node_deg: 昇交点赤経 [度]
                - argument_of_periapsis_deg: 近地点引数 [度]
                - true_anomaly_deg: 真近点角 [度]
        
        Returns:
            np.ndarray: 状態ベクトル [x, y, z, vx, vy, vz] [km, km/s]
        """
        a = elements['semi_major_axis_km']
        e = elements['eccentricity']
        i = np.radians(elements['inclination_deg'])
        raan = np.radians(elements['right_ascension_of_ascending_node_deg'])
        w = np.radians(elements['argument_of_periapsis_deg'])
        nu = np.radians(elements['true_anomaly_deg'])
        
        # 離心近点角（数値的に安定な計算）
        if e < 1e-8:  # 円軌道の場合
            E = nu
        else:
            E = 2 * np.arctan(np.sqrt((1-e)/(1+e)) * np.tan(nu/2))
        
        # 軌道面内座標系での位置
        x_orbit = a * (np.cos(E) - e)
        y_orbit = a * np.sqrt(1 - e**2) * np.sin(E)
        
        # 軌道面内座標系での速度
        n = np.sqrt(self.mu / a**3)  # 平均運動
        factor = n * a / (1 - e * np.cos(E))
        vx_orbit = -factor * np.sin(E)
        vy_orbit = factor * np.sqrt(1 - e**2) * np.cos(E)
        
        # 地心慣性座標系への変換
        cos_raan, sin_raan = np.cos(raan), np.sin(raan)
        cos_i, sin_i = np.cos(i), np.sin(i)
        cos_w, sin_w = np.cos(w), np.sin(w)
        
        # 回転行列の要素
        p11 = cos_raan * cos_w - sin_raan * sin_w * cos_i
        p12 = -cos_raan * sin_w - sin_raan * cos_w * cos_i
        p21 = sin_raan * cos_w + cos_raan * sin_w * cos_i
        p22 = -sin_raan * sin_w + cos_raan * cos_w * cos_i
        p31 = sin_w * sin_i
        p32 = cos_w * sin_i
        
        # 地心慣性座標系での位置・速度
        x = p11 * x_orbit + p12 * y_orbit
        y = p21 * x_orbit + p22 * y_orbit
        z = p31 * x_orbit + p32 * y_orbit
        
        vx = p11 * vx_orbit + p12 * vy_orbit
        vy = p21 * vx_orbit + p22 * vy_orbit
        vz = p31 * vx_orbit + p32 * vy_orbit
        
        return np.array([x, y, z, vx, vy, vz])
    
    def equations_of_motion(self, _t: float, state: np.ndarray, 
                          j2_perturbation: bool = True) -> np.ndarray:
        """
        運動方程式
        
        Args:
            _t: 時刻 [s] (未使用、scipyのインターフェースで必要)
            state: 状態ベクトル [x, y, z, vx, vy, vz] [km, km/s]
            j2_perturbation: J2摂動を考慮するかどうか
        
        Returns:
            np.ndarray: 状態ベクトルの時間微分 [vx, vy, vz, ax, ay, az]
        """
        x, y, z, vx, vy, vz = state
        r = np.sqrt(x**2 + y**2 + z**2)
        
        # 地球重力（点質量）
        ax = -self.mu * x / r**3
        ay = -self.mu * y / r**3
        az = -self.mu * z / r**3
        
        # J2摂動（地球の扁平性による影響）
        if j2_perturbation:
            j2_factor = 1.5 * self.j2 * self.mu * self.earth_radius**2 / r**5
            
            ax_j2 = j2_factor * x * (5 * z**2 / r**2 - 1)
            ay_j2 = j2_factor * y * (5 * z**2 / r**2 - 1)
            az_j2 = j2_factor * z * (5 * z**2 / r**2 - 3)
            
            ax += ax_j2
            ay += ay_j2
            az += az_j2
        
        return np.array([vx, vy, vz, ax, ay, az])
    
    def propagate_orbit(self, initial_state: np.ndarray, duration_hours: float,
                       time_step_minutes: float, j2_perturbation: bool = True) -> Tuple[np.ndarray, np.ndarray]:
        """
        軌道を数値積分で伝播
        
        Args:
            initial_state: 初期状態ベクトル [x, y, z, vx, vy, vz] [km, km/s]
            duration_hours: シミュレーション期間 [時間]
            time_step_minutes: 時間刻み [分]
            j2_perturbation: J2摂動を考慮するかどうか
        
        Returns:
            Tuple[np.ndarray, np.ndarray]: (時刻配列[s], 状態配列[km, km/s])
        """
        duration_seconds = duration_hours * 3600
        time_step_seconds = time_step_minutes * 60
        
        times = np.arange(0, duration_seconds + time_step_seconds, time_step_seconds)
        states = []
        
        # 数値積分器の初期化
        r = ode(lambda t, y: self.equations_of_motion(t, y, j2_perturbation))
        r.set_integrator('dopri5', atol=1e-8, rtol=1e-6)
        r.set_initial_value(initial_state, 0)
        
        states.append(initial_state.copy())
        
        for time in times[1:]:
            if r.successful():
                r.integrate(time)
                states.append(r.y.copy())
            else:
                raise RuntimeError("軌道計算が収束しませんでした")
        
        return times, np.array(states)
    
    def calculate_ground_track(self, times: np.ndarray, positions: np.ndarray, 
                             longitude_offset_deg: float = 0) -> Tuple[np.ndarray, np.ndarray]:
        """
        地表軌跡を計算（GMST使用で正確なECEF変換）
        
        Args:
            times: 時刻配列 [s]
            positions: 位置配列 [km] (N×3)
            longitude_offset_deg: 経度オフセット [度]
        
        Returns:
            Tuple[np.ndarray, np.ndarray]: (緯度配列[度], 経度配列[度])
        """
        lats, lons = [], []
        gmst0 = 0.0  # ラジアン
        
        for i, pos in enumerate(positions):
            x_eci, y_eci, z_eci = pos[:3]
            t = times[i]
            gmst = gmst0 + self.earth_omega * t
            
            # ECI to ECEF transformation
            cos_gmst = np.cos(gmst)
            sin_gmst = np.sin(gmst)
            x_ecef = cos_gmst * x_eci + sin_gmst * y_eci
            y_ecef = -sin_gmst * x_eci + cos_gmst * y_eci
            z_ecef = z_eci
            
            # Convert to lat/lon
            r_magnitude = np.sqrt(x_ecef**2 + y_ecef**2 + z_ecef**2)
            lat = np.degrees(np.arcsin(z_ecef / r_magnitude))
            lon = np.degrees(np.arctan2(y_ecef, x_ecef))
            lon += longitude_offset_deg
            
            # Normalize longitude to [-180, 180]
            while lon > 180:
                lon -= 360
            while lon < -180:
                lon += 360
            
            lats.append(lat)
            lons.append(lon)
        
        return np.array(lats), np.array(lons)
    
    def calculate_orbital_parameters(self, elements: Dict[str, float]) -> Dict[str, float]:
        """
        軌道パラメータを計算
        
        Args:
            elements: 軌道要素
        
        Returns:
            Dict[str, float]: 軌道パラメータ
                - altitude_perigee_km: 近地点高度 [km]
                - altitude_apogee_km: 遠地点高度 [km]
                - period_hours: 軌道周期 [時間]
                - period_minutes: 軌道周期 [分]
                - semi_major_axis_km: 軌道長半径 [km]
                - eccentricity: 離心率 [-]
        """
        a = elements['semi_major_axis_km']
        e = elements['eccentricity']
        
        altitude_perigee = a * (1 - e) - self.earth_radius
        altitude_apogee = a * (1 + e) - self.earth_radius
        period_seconds = 2 * np.pi * np.sqrt(a**3 / self.mu)
        period_hours = period_seconds / 3600
        period_minutes = period_seconds / 60
        
        return {
            'altitude_perigee_km': altitude_perigee,
            'altitude_apogee_km': altitude_apogee,
            'period_hours': period_hours,
            'period_minutes': period_minutes,
            'period_seconds': period_seconds,
            'semi_major_axis_km': a,
            'eccentricity': e
        }


def create_orbital_mechanics(constants: Optional[Dict[str, float]] = None) -> OrbitalMechanics:
    """
    OrbitalMechanicsインスタンスを作成するファクトリー関数
    
    Args:
        constants: 物理定数。Noneの場合はデフォルト値を使用
    
    Returns:
        OrbitalMechanics: 軌道力学計算インスタンス
    """
    return OrbitalMechanics(constants)


# 便利関数
def degrees_to_radians(degrees: float) -> float:
    """度をラジアンに変換"""
    return np.radians(degrees)


def radians_to_degrees(radians: float) -> float:
    """ラジアンを度に変換"""
    return np.degrees(radians)


def normalize_longitude(longitude_deg: float) -> float:
    """経度を[-180, 180]の範囲に正規化"""
    while longitude_deg > 180:
        longitude_deg -= 360
    while longitude_deg < -180:
        longitude_deg += 360
    return longitude_deg


def calculate_orbital_velocity(semi_major_axis_km: float, distance_km: float,
                             mu_km3_s2: float = OrbitalMechanics.DEFAULT_CONSTANTS['earth_mu_km3_s2']) -> float:
    """
    ビス・ビバの定理を使って軌道速度を計算
    
    Args:
        semi_major_axis_km: 軌道長半径 [km]
        distance_km: 地球中心からの距離 [km]
        mu_km3_s2: 地球重力定数 [km³/s²]
    
    Returns:
        float: 軌道速度 [km/s]
    """
    return np.sqrt(mu_km3_s2 * (2.0 / distance_km - 1.0 / semi_major_axis_km))


def calculate_escape_velocity(distance_km: float,
                            mu_km3_s2: float = OrbitalMechanics.DEFAULT_CONSTANTS['earth_mu_km3_s2']) -> float:
    """
    脱出速度を計算
    
    Args:
        distance_km: 地球中心からの距離 [km]
        mu_km3_s2: 地球重力定数 [km³/s²]
    
    Returns:
        float: 脱出速度 [km/s]
    """
    return np.sqrt(2.0 * mu_km3_s2 / distance_km)