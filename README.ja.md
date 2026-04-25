<p align="center">
  <img src="https://raw.githubusercontent.com/izag8216/bizpulse/main/docs/bizpulse-header.svg" alt="bizpulse — 個人事業ヘルスダッシュボード" width="100%">
</p>

<p align="center">
  <a href="https://pypi.org/project/bizpulse/"><img src="https://img.shields.io/badge/pypi-v0.1.0-blue?style=flat-square" alt="PyPI version"></a>
  <a href="https://github.com/izag8216/bizpulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="License"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9%2B-cyan?style=flat-square" alt="Python"></a>
</p>

---

**bizpulse** は個人事業主・フリーランサーのためのターミナル事業ヘルスダッシュボードです。売上・経費・バーンレート・キャッシュフロー予測・プロジェクト別ROIを一つのローカルTUIで一元管理します。

> 月末になって初めてキャッシュフローの問題に気づくことを防ぎます。

## 特徴

- **TUIダッシュボード** — Richによるインタラクティブ表示。売上・経費・バーンレート・ランウェイ・予測を一目で把握
- **トランザクション記録** — CLIから収入・支出をカテゴリ・プロジェクト付きで記録
- **バーンレート追跡** — 過去の経費データから自動計算
- **キャッシュフロー予測** — トレンドに基づく6ヶ月の予測
- **プロジェクトROI** — プロジェクトごとの収支分析
- **アラートしきい値** — YAMLで設定可能な警告（バーンレート、ランウェイ、現金残高）
- **完全ローカル** — SQLiteデータベース。アカウント不要、クラウド不使用、トラッキングなし
- **外部API不要** — すべてオフラインで動作

## インストール

```bash
pip install bizpulse
```

ソースから:

```bash
git clone https://github.com/izag8216/bizpulse.git
cd bizpulse
pip install -e .
```

## クイックスタート

```bash
# 最初のトランザクションを記録
bizpulse record revenue 300000 --project "Web制作A" --note "着手金"
bizpulse record expense 50000 --category software --note "Cursor Pro"
bizpulse record expense 15000 --category hosting --note "VPS"

# プロジェクトを追加
bizpulse project add "Web制作A" --rate 5000

# ダッシュボードを表示
bizpulse dashboard

# クイックヘルスチェック
bizpulse health

# キャッシュフロー予測
bizpulse forecast --months 6
```

## 使い方

```bash
# TUIダッシュボード表示
bizpulse dashboard                          # 今月
bizpulse dashboard --period quarter         # 今四半期
bizpulse dashboard --period year            # 今年

# トランザクション記録
bizpulse record revenue 300000 --project "Web制作A" --note "着手金"
bizpulse record expense 50000 --category software --note "Cursor Pro"

# 一覧表示
bizpulse list                                # すべて
bizpulse list --type revenue                 # 収入のみ
bizpulse list --start 2026-04-01 --end 2026-04-30  # 期間指定

# プロジェクト管理
bizpulse project add "新規プロジェクト" --rate 5000
bizpulse projects                            # 一覧

# ヘルスチェック
bizpulse health

# 予測
bizpulse forecast --months 12

# 削除
bizpulse delete 42
```

## 設定

すべてのデータは `~/.bizpulse/` に保存されます。`~/.bizpulse/config.yaml` を作成してカスタマイズ:

```yaml
thresholds:
  burn_rate_warning: 300000    # 月間バーンレート警告
  burn_rate_critical: 500000   # 月間バーンレート危険
  runway_warning_months: 6     # ランウェイ警告
  runway_critical_months: 3    # ランウェイ危険
  utilization_low_pct: 50.0    # 低稼働率警告

display:
  currency_symbol: "¥"
  date_format: "%Y-%m-%d"
```

デフォルトに戻す: `rm ~/.bizpulse/config.yaml`

## ダッシュボード指標

| 指標 | 説明 |
|------|------|
| **売上 (Revenue)** | 期間内の総収入 |
| **経費 (Expenses)** | 期間内の総コスト |
| **純利益 (Net Income)** | 売上 - 経費 |
| **現金残高 (Cash Balance)** | 全トランザクションの累積ネット |
| **バーンレート (Burn Rate)** | 月間平均経費（直近3ヶ月） |
| **ランウェイ (Runway)** | 現金残高がバーンレートをカバーできる月数 |
| **プロジェクトROI** | プロジェクトごとの収支 |
| **予測 (Forecast)** | 6ヶ月のキャッシュフロー投影 |

## 必要環境

- Python 3.9+
- 外部API不要
- 依存: `click`, `rich`, `pyyaml`

## ライセンス

MIT License. [LICENSE](./LICENSE) を参照。
