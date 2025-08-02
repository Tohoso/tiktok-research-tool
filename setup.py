#!/usr/bin/env python3
"""
TikTokリサーチツール - セットアップスクリプト
自動的に環境をセットアップし、必要な依存関係をインストールします
"""

import os
import sys
import subprocess
import json
import platform
from pathlib import Path

def print_header():
    """ヘッダーを表示"""
    print("🚀 TikTokリサーチツール - セットアップ")
    print("=" * 50)
    print("バイラルコンテンツ分析ツールのセットアップを開始します")
    print()

def check_python_version():
    """Python バージョンをチェック"""
    print("🐍 Python バージョンをチェック中...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8以上が必要です")
        print(f"現在のバージョン: {version.major}.{version.minor}.{version.micro}")
        print("https://www.python.org/downloads/ からPythonをアップデートしてください")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} が検出されました")
    return True

def check_system_info():
    """システム情報を表示"""
    print("💻 システム情報:")
    print(f"  OS: {platform.system()} {platform.release()}")
    print(f"  アーキテクチャ: {platform.machine()}")
    print(f"  プロセッサ: {platform.processor()}")
    print()

def install_dependencies():
    """依存関係をインストール"""
    print("📦 依存関係をインストール中...")
    
    try:
        # requirements.txtの存在確認
        if not os.path.exists('requirements.txt'):
            print("❌ requirements.txt が見つかりません")
            return False
        
        # pipのアップグレード
        print("  pip をアップグレード中...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], 
                      check=True, capture_output=True)
        
        # 依存関係のインストール
        print("  パッケージをインストール中...")
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                               check=True, capture_output=True, text=True)
        
        print("✅ 依存関係のインストールが完了しました")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 依存関係のインストールに失敗しました: {e}")
        print(f"エラー出力: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ 予期しないエラーが発生しました: {e}")
        return False

def create_config_file():
    """設定ファイルを作成"""
    print("⚙️ 設定ファイルをセットアップ中...")
    
    config_path = 'config.json'
    
    if os.path.exists(config_path):
        response = input(f"設定ファイル '{config_path}' が既に存在します。上書きしますか？ (y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("設定ファイルの作成をスキップしました")
            return True
    
    try:
        # サンプル設定ファイルを作成
        subprocess.run([sys.executable, 'main.py', '--create-config'], check=True)
        print("✅ 設定ファイルが作成されました")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 設定ファイルの作成に失敗しました: {e}")
        return False

def run_tests():
    """テストを実行"""
    print("🧪 基本テストを実行中...")
    
    try:
        # 基本的な動作テスト
        result = subprocess.run([sys.executable, '-c', 'import main; print("✅ メインモジュールのインポートに成功")'], 
                               check=True, capture_output=True, text=True)
        print(result.stdout.strip())
        
        # 設定ファイルの読み込みテスト
        if os.path.exists('config.json'):
            result = subprocess.run([sys.executable, '-c', 
                                   'from main import TikTokResearchTool; tool = TikTokResearchTool("config.json"); print("✅ 設定ファイルの読み込みに成功")'], 
                                   check=True, capture_output=True, text=True)
            print(result.stdout.strip())
        
        print("✅ 基本テストが完了しました")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ テストに失敗しました: {e}")
        print(f"エラー出力: {e.stderr}")
        return False

def create_sample_scripts():
    """サンプルスクリプトを作成"""
    print("📝 サンプルスクリプトを作成中...")
    
    # 実行用バッチファイル（Windows）
    if platform.system() == "Windows":
        batch_content = """@echo off
echo TikTokリサーチツールを実行中...
python main.py
pause
"""
        with open('run_tiktok_research.bat', 'w', encoding='utf-8') as f:
            f.write(batch_content)
        print("✅ run_tiktok_research.bat を作成しました")
    
    # 実行用シェルスクリプト（Mac/Linux）
    else:
        shell_content = """#!/bin/bash
echo "TikTokリサーチツールを実行中..."
python3 main.py
"""
        with open('run_tiktok_research.sh', 'w', encoding='utf-8') as f:
            f.write(shell_content)
        
        # 実行権限を付与
        os.chmod('run_tiktok_research.sh', 0o755)
        print("✅ run_tiktok_research.sh を作成しました")

def print_next_steps():
    """次のステップを表示"""
    print("\n🎉 セットアップが完了しました！")
    print("=" * 50)
    print("次のステップ:")
    print()
    print("1️⃣ API キーの設定")
    print("   config.json ファイルを編集して以下を設定してください:")
    print("   - rapidapi_key: RapidAPI のTikTok APIキー")
    print("   - twitter_bearer_token: Twitter API のBearer Token")
    print("   - spreadsheet_id: Google スプレッドシートのID")
    print()
    print("2️⃣ Google Sheets API の設定")
    print("   setup_google_sheets.md の手順に従って設定してください")
    print()
    print("3️⃣ ツールの実行")
    
    if platform.system() == "Windows":
        print("   run_tiktok_research.bat をダブルクリック")
        print("   または: python main.py")
    else:
        print("   ./run_tiktok_research.sh")
        print("   または: python3 main.py")
    
    print()
    print("4️⃣ テストの実行")
    print("   python test_suite.py")
    print("   python test_google_sheets.py")
    print()
    print("📖 詳細な使用方法は README.md を参照してください")
    print()
    print("🆘 問題が発生した場合:")
    print("   - ログファイル tiktok_research.log を確認")
    print("   - README.md のトラブルシューティングセクションを参照")

def interactive_setup():
    """対話式セットアップ"""
    print("🔧 対話式セットアップを開始します")
    print()
    
    # API キーの設定
    setup_apis = input("API キーを今すぐ設定しますか？ (y/N): ").strip().lower()
    
    if setup_apis in ['y', 'yes']:
        print("\n📡 API キーの設定")
        
        # RapidAPI キー
        rapidapi_key = input("RapidAPI キーを入力してください (スキップする場合は Enter): ").strip()
        
        # Twitter Bearer Token
        twitter_token = input("Twitter Bearer Token を入力してください (スキップする場合は Enter): ").strip()
        
        # Google スプレッドシート ID
        spreadsheet_id = input("Google スプレッドシート ID を入力してください (スキップする場合は Enter): ").strip()
        
        # 設定ファイルを更新
        if any([rapidapi_key, twitter_token, spreadsheet_id]):
            try:
                with open('config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                if rapidapi_key:
                    config['rapidapi_key'] = rapidapi_key
                if twitter_token:
                    config['twitter_bearer_token'] = twitter_token
                if spreadsheet_id:
                    config['google_sheets']['spreadsheet_id'] = spreadsheet_id
                
                with open('config.json', 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2, ensure_ascii=False)
                
                print("✅ 設定ファイルを更新しました")
                
            except Exception as e:
                print(f"❌ 設定ファイルの更新に失敗しました: {e}")
    
    # テスト実行
    run_test = input("\n基本テストを実行しますか？ (Y/n): ").strip().lower()
    
    if run_test not in ['n', 'no']:
        print("\n🧪 基本テストを実行中...")
        try:
            # ダミーデータでのテスト実行
            result = subprocess.run([sys.executable, 'main.py'], 
                                   check=True, capture_output=True, text=True, timeout=30)
            print("✅ 基本テストが成功しました")
            print("📊 テスト結果:")
            # 最後の数行を表示
            lines = result.stdout.strip().split('\n')
            for line in lines[-10:]:
                if line.strip():
                    print(f"  {line}")
        except subprocess.TimeoutExpired:
            print("⚠️ テストがタイムアウトしました（正常な場合があります）")
        except subprocess.CalledProcessError as e:
            print(f"⚠️ テストでエラーが発生しました: {e}")
            print("設定を確認してから再度実行してください")

def main():
    """メイン関数"""
    print_header()
    
    # システム情報の表示
    check_system_info()
    
    # Python バージョンチェック
    if not check_python_version():
        sys.exit(1)
    
    # 依存関係のインストール
    if not install_dependencies():
        print("\n❌ セットアップに失敗しました")
        sys.exit(1)
    
    # 設定ファイルの作成
    if not create_config_file():
        print("\n❌ セットアップに失敗しました")
        sys.exit(1)
    
    # 基本テストの実行
    if not run_tests():
        print("\n⚠️ 基本テストに失敗しましたが、セットアップは継続します")
    
    # サンプルスクリプトの作成
    create_sample_scripts()
    
    # 対話式セットアップ
    interactive_mode = input("\n対話式セットアップを実行しますか？ (Y/n): ").strip().lower()
    
    if interactive_mode not in ['n', 'no']:
        interactive_setup()
    
    # 次のステップを表示
    print_next_steps()

if __name__ == '__main__':
    main()

