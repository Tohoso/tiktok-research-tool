# Google Sheets API セットアップガイド

このガイドでは、TikTokリサーチツールでGoogle Sheetsに結果を出力するための設定方法を説明します。

## 1. Google Cloud Console での設定

### 1.1 プロジェクトの作成
1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成するか、既存のプロジェクトを選択
3. プロジェクト名を「TikTok Research Tool」などに設定

### 1.2 Google Sheets API の有効化
1. 左側のメニューから「APIとサービス」→「ライブラリ」を選択
2. 「Google Sheets API」を検索
3. 「Google Sheets API」をクリックして「有効にする」

### 1.3 認証情報の作成
1. 左側のメニューから「APIとサービス」→「認証情報」を選択
2. 「認証情報を作成」→「OAuth クライアント ID」を選択
3. 「同意画面を設定」をクリック（初回のみ）

#### OAuth 同意画面の設定
1. **ユーザータイプ**: 「外部」を選択（個人利用の場合）
2. **アプリ情報**:
   - アプリ名: `TikTok Research Tool`
   - ユーザーサポートメール: あなたのGmailアドレス
   - デベロッパーの連絡先情報: あなたのGmailアドレス
3. **スコープ**: デフォルトのまま「保存して次へ」
4. **テストユーザー**: あなたのGmailアドレスを追加
5. 「保存して次へ」で完了

#### OAuth クライアント ID の作成
1. 「認証情報を作成」→「OAuth クライアント ID」を選択
2. **アプリケーションの種類**: 「デスクトップアプリケーション」
3. **名前**: `TikTok Research Tool Desktop`
4. 「作成」をクリック

### 1.4 認証情報のダウンロード
1. 作成されたOAuth クライアントの右側にあるダウンロードアイコンをクリック
2. JSONファイルをダウンロード
3. ファイル名を `credentials.json` に変更
4. TikTokリサーチツールのフォルダに配置

## 2. Google Sheets の準備

### 2.1 スプレッドシートの作成
1. [Google Sheets](https://sheets.google.com/) にアクセス
2. 「空白」をクリックして新しいスプレッドシートを作成
3. スプレッドシートの名前を「TikTokリサーチ結果」などに変更

### 2.2 スプレッドシート ID の取得
1. スプレッドシートのURLを確認
   ```
   https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit#gid=0
   ```
2. `SPREADSHEET_ID` の部分をコピー
3. `config.json` の `spreadsheet_id` に設定

## 3. 設定ファイルの更新

`config.json` ファイルを編集して、スプレッドシートIDを設定します：

```json
{
  "collect_tiktok": true,
  "collect_twitter": true,
  "rapidapi_key": "YOUR_RAPIDAPI_KEY_HERE",
  "twitter_bearer_token": "YOUR_TWITTER_BEARER_TOKEN_HERE",
  "tiktok_filters": {
    "min_views": 500000,
    "exclude_verified": true,
    "max_account_posts": 1
  },
  "twitter_filters": {
    "min_retweets": 1000,
    "max_followers": 1000
  },
  "search_queries": {
    "tiktok": [
      "viral",
      "trending",
      "fyp",
      "料理",
      "レシピ",
      "ダンス",
      "歌",
      "コメディ"
    ]
  },
  "google_sheets": {
    "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"
  }
}
```

## 4. 初回認証

### 4.1 ツールの実行
```bash
python main.py
```

### 4.2 認証フローの完了
1. ツール実行時にブラウザが自動で開きます
2. Googleアカウントでログイン
3. 「TikTok Research Tool が Google アカウントへのアクセスをリクエストしています」と表示
4. 「許可」をクリック
5. 「認証フローが完了しました」と表示されたらブラウザを閉じる

### 4.3 認証情報の保存
- 初回認証後、`token.pickle` ファイルが作成されます
- このファイルにより、次回以降は自動認証されます
- `token.pickle` は削除しないでください

## 5. 動作確認

### 5.1 テスト実行
```bash
python main.py
```

### 5.2 結果の確認
1. コンソールに「Googleスプレッドシートに○件のデータを保存しました」と表示
2. スプレッドシートURLがコンソールに表示
3. ブラウザでスプレッドシートを開いて結果を確認

## 6. トラブルシューティング

### 6.1 よくあるエラー

#### `credentials.json が見つかりません`
**原因**: 認証情報ファイルが正しい場所に配置されていない
**解決方法**: 
- `credentials.json` がツールのフォルダにあることを確認
- ファイル名が正確であることを確認

#### `403 Forbidden エラー`
**原因**: スプレッドシートへのアクセス権限がない
**解決方法**:
- スプレッドシートIDが正しいことを確認
- スプレッドシートの共有設定を確認
- 認証に使用したGoogleアカウントでスプレッドシートにアクセスできることを確認

#### `400 Bad Request エラー`
**原因**: OAuth設定に問題がある
**解決方法**:
- Google Cloud Consoleで同意画面の設定を確認
- テストユーザーに自分のメールアドレスが追加されているか確認
- `token.pickle` を削除して再認証

### 6.2 認証のリセット

認証に問題がある場合は、以下の手順でリセットできます：

1. `token.pickle` ファイルを削除
2. ツールを再実行
3. 認証フローを再度完了

### 6.3 複数のGoogleアカウント

複数のGoogleアカウントを使用している場合：

1. 認証時に正しいアカウントを選択
2. スプレッドシートが選択したアカウントで作成されていることを確認
3. 必要に応じて、ブラウザでGoogleアカウントを切り替え

## 7. セキュリティ注意事項

### 7.1 認証情報の管理
- `credentials.json` と `token.pickle` は機密情報です
- これらのファイルを他人と共有しないでください
- GitHubなどの公開リポジトリにアップロードしないでください

### 7.2 アクセス権限
- ツールは最小限の権限（Sheets API のみ）でアクセスします
- 他のGoogle サービスにはアクセスしません
- 必要に応じて、Google Cloud Console でアクセス権限を確認できます

## 8. 高度な設定

### 8.1 複数のスプレッドシート

複数のプロジェクトで異なるスプレッドシートを使用する場合：

1. プロジェクトごとに設定ファイルを作成
2. `--config` オプションで設定ファイルを指定

```bash
python main.py --config project1_config.json
python main.py --config project2_config.json
```

### 8.2 自動実行

定期的にデータを収集する場合は、cronやタスクスケジューラーを使用：

```bash
# 毎日午前9時に実行（Linux/Mac）
0 9 * * * cd /path/to/tiktok-research-simple && python main.py
```

これで Google Sheets API の設定は完了です。ツールを実行して、バイラルコンテンツの分析結果をスプレッドシートで確認してください。

