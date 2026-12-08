# keiba-lab

競馬予想を発走前に固定し、買い方を検証するための小さなリポジトリ。的中を保証するものではなく、自動購入やオッズ取得はしません。

- [2026年の過去ログ（7レース）](docs/archive-2026.md)
- [戦略 v0.2](docs/strategy.md)
- [除外候補で確率を補正する紙上実験](docs/screening-experiment.md)
- [発走前ログ](docs/pre-race-template.md) / [結果と振り返り](docs/review-template.md)

## 使い方

1. 発走前ログに評価・オッズ取得時刻・候補・見送り理由を記録し、コミットする。
2. 確定後の結果は別のファイルに書く。実購入と紙上の結果を混ぜない。
3. 紙上精算は `data/paper.example.jsonl` を参考に記録し、`python3 summary.py データファイル.jsonl` で集計する。例の数字は架空。

自分の購入履歴を集計する場合は `data/actual.local.jsonl` に保存。これは Git の対象外。個人の収支や購入明細はこの公開リポジトリには入れない。

`python3 -m unittest discover -s tests`
