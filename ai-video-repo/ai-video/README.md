# AI動画メーカー(文字カード+AI音声の縦動画)

`script.json` を書き換えて push、または Actions タブから **Run workflow** を押すと、
`video` という名前で `video.mp4`(1080x1920)がダウンロードできます。

## 使い方
1. このフォルダ一式をGitHubの新しいリポジトリにアップロード
2. Actions タブ → "Make video" → Run workflow
3. 完了後、ページ下部の Artifacts から `video` をダウンロード
4. CapCutなどでBGMや映像素材を足してSNSに投稿

## 調整
- 声: `script.json` の `voice`(例: `ja-JP-KeitaNeural` で男性声)、`rate` で速さ
- 場面は `scenes` を増減。1場面は約20〜30秒
- 投稿時はSNSのAI生成ラベルを設定し、BGMは商用利用可能なものを使ってください
