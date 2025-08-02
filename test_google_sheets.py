#!/usr/bin/env python3
"""
Google Sheets連携テストスクリプト
TikTokリサーチツールのGoogle Sheets機能をテストします
"""

import json
import os
import sys
from datetime import datetime
import pandas as pd

# メインモジュールをインポート
from main import TikTokResearchTool

def test_google_sheets_connection():
    """Google Sheets接続テスト"""
    print("🔍 Google Sheets接続テストを開始します...")
    
    # テスト用設定の作成
    test_config = {
        "collect_tiktok": False,
        "collect_twitter": False,
        "google_sheets": {
            "spreadsheet_id": "TEST_SPREADSHEET_ID"
        }
    }
    
    # 設定ファイルを一時的に作成
    with open('test_config.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2, ensure_ascii=False)
    
    try:
        # ツールを初期化
        tool = TikTokResearchTool('test_config.json')
        
        if tool.sheets_service:
            print("✅ Google Sheets APIの初期化に成功しました")
            return True
        else:
            print("❌ Google Sheets APIの初期化に失敗しました")
            print("💡 credentials.jsonファイルが存在することを確認してください")
            return False
            
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        return False
    finally:
        # テスト用設定ファイルを削除
        if os.path.exists('test_config.json'):
            os.remove('test_config.json')

def test_spreadsheet_access(spreadsheet_id: str):
    """スプレッドシートアクセステスト"""
    print(f"🔍 スプレッドシート {spreadsheet_id} へのアクセステストを開始します...")
    
    # テスト用設定の作成
    test_config = {
        "collect_tiktok": False,
        "collect_twitter": False,
        "google_sheets": {
            "spreadsheet_id": spreadsheet_id
        }
    }
    
    # 設定ファイルを一時的に作成
    with open('test_config.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2, ensure_ascii=False)
    
    try:
        # ツールを初期化
        tool = TikTokResearchTool('test_config.json')
        
        if not tool.sheets_service:
            print("❌ Google Sheets APIが初期化されていません")
            return False
        
        # スプレッドシートの情報を取得
        spreadsheet = tool.sheets_service.spreadsheets().get(
            spreadsheetId=spreadsheet_id
        ).execute()
        
        print(f"✅ スプレッドシートにアクセスできました")
        print(f"📊 タイトル: {spreadsheet['properties']['title']}")
        print(f"📄 シート数: {len(spreadsheet['sheets'])}")
        
        # 既存のシート一覧を表示
        print("📋 既存のシート:")
        for sheet in spreadsheet['sheets']:
            sheet_title = sheet['properties']['title']
            sheet_id = sheet['properties']['sheetId']
            print(f"  - {sheet_title} (ID: {sheet_id})")
        
        return True
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        if "404" in str(e):
            print("💡 スプレッドシートIDが正しいことを確認してください")
        elif "403" in str(e):
            print("💡 スプレッドシートへのアクセス権限があることを確認してください")
        return False
    finally:
        # テスト用設定ファイルを削除
        if os.path.exists('test_config.json'):
            os.remove('test_config.json')

def test_data_write(spreadsheet_id: str):
    """データ書き込みテスト"""
    print(f"🔍 スプレッドシート {spreadsheet_id} へのデータ書き込みテストを開始します...")
    
    # テスト用設定の作成
    test_config = {
        "collect_tiktok": False,
        "collect_twitter": False,
        "google_sheets": {
            "spreadsheet_id": spreadsheet_id
        }
    }
    
    # 設定ファイルを一時的に作成
    with open('test_config.json', 'w', encoding='utf-8') as f:
        json.dump(test_config, f, indent=2, ensure_ascii=False)
    
    try:
        # ツールを初期化
        tool = TikTokResearchTool('test_config.json')
        
        if not tool.sheets_service:
            print("❌ Google Sheets APIが初期化されていません")
            return False
        
        # テスト用データの作成
        test_data = [
            {
                'platform': 'TikTok',
                'viral_score': 8.5,
                'view_count': 1000000,
                'like_count': 50000,
                'comment_count': 5000,
                'share_count': 2000,
                'title': 'テスト動画 #1',
                'hashtags': 'test, viral',
                'account_username': 'test_user',
                'account_display_name': 'テストユーザー',
                'account_follower_count': 10000,
                'account_verified': False,
                'created_time': datetime.now(),
                'video_url': 'https://example.com/test_video',
                'collected_at': datetime.now()
            },
            {
                'platform': 'Twitter',
                'viral_score': 7.2,
                'retweet_count': 5000,
                'like_count': 20000,
                'reply_count': 500,
                'quote_count': 200,
                'text': 'テスト投稿 #viral #test',
                'account_username': 'test_twitter',
                'account_display_name': 'テストTwitterユーザー',
                'account_follower_count': 5000,
                'account_verified': False,
                'created_time': datetime.now(),
                'collected_at': datetime.now()
            }
        ]
        
        # テスト用シート名
        test_sheet_name = f'テスト_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
        
        # データを書き込み
        tool.save_to_google_sheets(test_data, spreadsheet_id, test_sheet_name)
        
        print(f"✅ データの書き込みに成功しました")
        print(f"📄 シート名: {test_sheet_name}")
        print(f"📊 データ件数: {len(test_data)}件")
        print(f"🔗 URL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
        
        return True
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        return False
    finally:
        # テスト用設定ファイルを削除
        if os.path.exists('test_config.json'):
            os.remove('test_config.json')

def interactive_test():
    """対話式テスト"""
    print("🚀 TikTokリサーチツール - Google Sheets連携テスト")
    print("=" * 60)
    
    # 1. 接続テスト
    print("\n1️⃣ Google Sheets API接続テスト")
    if not test_google_sheets_connection():
        print("\n❌ Google Sheets APIの設定を完了してから再実行してください")
        print("📖 詳細は setup_google_sheets.md を参照してください")
        return
    
    # 2. スプレッドシートIDの入力
    print("\n2️⃣ スプレッドシートアクセステスト")
    spreadsheet_id = input("📝 テスト用スプレッドシートIDを入力してください: ").strip()
    
    if not spreadsheet_id:
        print("❌ スプレッドシートIDが入力されていません")
        return
    
    if not test_spreadsheet_access(spreadsheet_id):
        print("\n❌ スプレッドシートへのアクセスに失敗しました")
        print("💡 以下を確認してください:")
        print("  - スプレッドシートIDが正しいこと")
        print("  - スプレッドシートへのアクセス権限があること")
        print("  - 認証に使用したGoogleアカウントでスプレッドシートを作成していること")
        return
    
    # 3. データ書き込みテスト
    print("\n3️⃣ データ書き込みテスト")
    confirm = input("📝 テストデータを書き込みますか？ (y/N): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        if test_data_write(spreadsheet_id):
            print("\n✅ 全てのテストが正常に完了しました！")
            print("🎉 TikTokリサーチツールでGoogle Sheetsを使用する準備ができました")
        else:
            print("\n❌ データ書き込みテストに失敗しました")
    else:
        print("\n✅ 接続テストが正常に完了しました！")
        print("🎉 TikTokリサーチツールでGoogle Sheetsを使用する準備ができました")

def main():
    """メイン関数"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "connection":
            test_google_sheets_connection()
        elif command == "access" and len(sys.argv) > 2:
            spreadsheet_id = sys.argv[2]
            test_spreadsheet_access(spreadsheet_id)
        elif command == "write" and len(sys.argv) > 2:
            spreadsheet_id = sys.argv[2]
            test_data_write(spreadsheet_id)
        else:
            print("使用方法:")
            print("  python test_google_sheets.py connection")
            print("  python test_google_sheets.py access SPREADSHEET_ID")
            print("  python test_google_sheets.py write SPREADSHEET_ID")
            print("  python test_google_sheets.py  # 対話式テスト")
    else:
        interactive_test()

if __name__ == '__main__':
    main()

