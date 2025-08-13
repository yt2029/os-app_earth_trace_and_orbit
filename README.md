# Earth Trace and Orbit - Streamlit App

🛰️ **教育用軌道可視化ツール** - 人工衛星の軌道と地表軌跡をインタラクティブに学習できるWebアプリケーション

[![Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## 🌟 特徴

- **3D軌道可視化**: インタラクティブな3次元地球・軌道表示
- **地表軌跡表示**: 衛星の地表通過経路をリアルタイム計算
- **プリセット軌道**: ISS、太陽同期軌道、準天頂軌道など主要軌道を収録
- **パラメータ調整**: 軌道要素をリアルタイムで変更・可視化
- **アニメーション機能**: 軌道の時間変化を動的に表示
- **技術解説**: 軌道力学の基礎理論を分かりやすく説明
- **設定エクスポート**: 軌道パラメータをJSONで保存・共有

## 🎯 対象ユーザー

- 宇宙工学・航空宇宙工学の学習者
- 軌道力学に興味がある研究者・エンジニア
- STEM教育関係者
- 人工衛星や宇宙技術に関心がある一般の方

## 🚀 クイックスタート

### 必要な環境
- Python 3.8以上
- pip パッケージマネージャー

### インストールと実行

```bash
# リポジトリをクローン
git clone https://github.com/your-username/earth_trace_and_orbit.git
cd earth_trace_and_orbit

# 依存関係をインストール
pip install -r requirements.txt

# アプリを起動
streamlit run app.py
```

ブラウザで `http://localhost:8501` にアクセス

## 📊 機能詳細

### 1. 3D軌道可視化
- **地心慣性座標系（ECI）** での3次元表示
- 地球、軌道、地表軌跡の同時表示
- 地軸・赤道面の可視化
- アニメーション再生機能

### 2. プリセット軌道
| 軌道タイプ | 高度 | 軌道周期 | 特徴 |
|-----------|------|----------|------|
| ISS | 408 km | 93分 | 国際宇宙ステーション軌道 |
| 太陽同期軌道 | 800 km | 100分 | 常に同じ太陽時間で通過 |
| 静止軌道 | 35,786 km | 24時間 | 地表から静止して見える |
| **準天頂軌道** | 32,000-40,000 km | 23h56m | **日本上空で8の字軌道** |
| 極軌道 | 800 km | 100分 | 地球の極を通過 |

### 3. 軌道パラメータ
- **軌道長半径** (a): 軌道の大きさ
- **離心率** (e): 軌道の楕円の程度
- **軌道傾斜角** (i): 赤道面との角度
- **昇交点赤経** (Ω): 軌道面の向き
- **近地点引数** (ω): 軌道内の向き
- **真近点角** (ν): 衛星の現在位置

### 4. 高精度計算
- **Runge-Kutta積分** による軌道伝播
- **J2摂動** による地球扁平性の考慮
- **GMST変換** による正確な地表軌跡計算
- 物理定数は最新の標準値を使用

## 🛰️ 準天頂軌道（QZS）の特殊性

本アプリの目玉機能として、日本の**みちびき衛星**で使用される準天頂軌道をサポート：

- **8の字軌道**: 日本上空で特徴的な8の字パターンを描画
- **長時間滞在**: 日本上空に1日の多くの時間滞在
- **GPS補完**: 高精度測位サービスを提供
- **恒星日同期**: 23時間56分4秒で1周期

## 📖 技術解説

アプリ内の「技術説明」タブでは以下を詳細解説：

- **軌道要素**: ケプラー要素の意味と役割
- **座標系**: ECI/ECEF座標系の違い
- **計算手法**: 数値積分・座標変換の原理
- **プリセット軌道**: 各軌道の特徴と用途

## 🔧 開発・カスタマイズ

### ファイル構成
```
earth_trace_and_orbit/
├── app.py                    # メインStreamlitアプリケーション
├── orbital_mechanics.py      # 軌道力学計算モジュール（再利用可能）
├── example_usage.py          # 使用例とサンプルスクリプト
├── parameter_default.json    # デフォルト軌道パラメータ
├── requirements.txt          # Python依存関係
└── README.md                # このファイル
```

## 🛠️ 軌道計算モジュール（独立使用）

`orbital_mechanics.py` は軌道計算機能を独立したモジュールとして提供。他のプロジェクトでも再利用可能です。

### 基本使用方法
```python
from orbital_mechanics import create_orbital_mechanics

# 軌道計算インスタンスを作成
calc = create_orbital_mechanics()

# ISS軌道要素
elements = {
    'semi_major_axis_km': 6793.0,
    'eccentricity': 0.0006,
    'inclination_deg': 51.6,
    'right_ascension_of_ascending_node_deg': 0.0,
    'argument_of_periapsis_deg': 0.0,
    'true_anomaly_deg': 0.0
}

# 初期状態ベクトルを計算
initial_state = calc.orbital_elements_to_state_vector(elements)

# 軌道を24時間伝播
times, states = calc.propagate_orbit(initial_state, 24.0, 5.0)

# 地表軌跡を計算
positions = states[:, :3]
lats, lons = calc.calculate_ground_track(times, positions)
```

### 使用例の実行
```bash
python example_usage.py
```

### 主要クラス・関数
- `OrbitalMechanics`: メインの軌道計算クラス
- `orbital_elements_to_state_vector()`: 軌道要素→状態ベクトル変換
- `propagate_orbit()`: 数値積分による軌道伝播
- `calculate_ground_track()`: 地表軌跡計算
- `calculate_orbital_parameters()`: 軌道パラメータ算出

### カスタム軌道の追加
1. `parameter_default.json`の`preset_orbits`セクションに新しい軌道を追加
2. 軌道要素を適切に設定
3. アプリを再起動

### 設定ファイル
```json
{
  "orbital_elements": {
    "semi_major_axis_km": 42164.170,
    "eccentricity": 0.075,
    "inclination_deg": 41.0,
    "right_ascension_of_ascending_node_deg": 274.0,
    "argument_of_periapsis_deg": 270.0,
    "true_anomaly_deg": 180.0
  }
}
```

## 🎓 教育活用例

- **軌道力学の講義**: パラメータ変更による軌道変化の理解
- **宇宙ミッション設計**: 目的に応じた軌道選択の学習
- **STEM教育**: 数学・物理の実用例として活用
- **研究発表**: 軌道解析結果の可視化ツールとして利用

## 🤝 貢献

プルリクエスト・Issue報告を歓迎します：

1. このリポジトリをフォーク
2. 機能ブランチを作成 (`git checkout -b feature/amazing-feature`)
3. コミット (`git commit -m 'Add amazing feature'`)
4. プッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

## 📝 ライセンス

このプロジェクトは MIT License の下で公開されています。詳細は [LICENSE](LICENSE) ファイルを参照してください。

## 🙋‍♂️ サポート・問い合わせ

- **Issues**: バグ報告・機能要望は [GitHub Issues](https://github.com/your-username/earth_trace_and_orbit/issues)
- **Discussions**: 使用方法・技術的議論は [GitHub Discussions](https://github.com/your-username/earth_trace_and_orbit/discussions)

## 🔗 関連リンク

- [orbit society tools jp](https://orbit-society-tools-jp.example.com) - メインウェブサイト
- [Streamlit Documentation](https://docs.streamlit.io)
- [軌道力学入門](https://example.com/orbital-mechanics) - 理論的背景

---

**orbit society tools jp** プロジェクトの一部として開発