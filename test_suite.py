#!/usr/bin/env python3
"""
TikTokリサーチツール - 包括的テストスイート
全ての機能をテストして品質を保証します
"""

import unittest
import json
import os
import tempfile
import shutil
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import pandas as pd

# メインモジュールをインポート
from main import TikTokResearchTool

class TestTikTokResearchTool(unittest.TestCase):
    """TikTokリサーチツールのテストクラス"""
    
    def setUp(self):
        """テスト前の準備"""
        self.test_dir = tempfile.mkdtemp()
        self.test_config_path = os.path.join(self.test_dir, 'test_config.json')
        
        # テスト用設定
        self.test_config = {
            "collect_tiktok": True,
            "collect_twitter": True,
            "rapidapi_key": "test_rapidapi_key",
            "twitter_bearer_token": "test_twitter_token",
            "tiktok_filters": {
                "min_views": 100000,
                "exclude_verified": True,
                "max_account_posts": 5
            },
            "twitter_filters": {
                "min_retweets": 100,
                "max_followers": 5000
            },
            "search_queries": {
                "tiktok": ["test", "viral"]
            },
            "google_sheets": {
                "spreadsheet_id": "test_spreadsheet_id"
            }
        }
        
        # 設定ファイルを作成
        with open(self.test_config_path, 'w', encoding='utf-8') as f:
            json.dump(self.test_config, f, indent=2, ensure_ascii=False)
    
    def tearDown(self):
        """テスト後のクリーンアップ"""
        shutil.rmtree(self.test_dir)
    
    def test_config_loading(self):
        """設定ファイル読み込みテスト"""
        tool = TikTokResearchTool(self.test_config_path)
        
        self.assertEqual(tool.config['collect_tiktok'], True)
        self.assertEqual(tool.config['collect_twitter'], True)
        self.assertEqual(tool.config['rapidapi_key'], "test_rapidapi_key")
        self.assertEqual(tool.config['tiktok_filters']['min_views'], 100000)
    
    def test_config_file_not_found(self):
        """存在しない設定ファイルのテスト"""
        with self.assertRaises(SystemExit):
            TikTokResearchTool('nonexistent_config.json')
    
    def test_invalid_json_config(self):
        """不正なJSON設定ファイルのテスト"""
        invalid_config_path = os.path.join(self.test_dir, 'invalid_config.json')
        with open(invalid_config_path, 'w') as f:
            f.write('invalid json content')
        
        with self.assertRaises(SystemExit):
            TikTokResearchTool(invalid_config_path)
    
    def test_dummy_tiktok_data_generation(self):
        """TikTokダミーデータ生成テスト"""
        tool = TikTokResearchTool(self.test_config_path)
        dummy_data = tool._generate_dummy_tiktok_data()
        
        self.assertIsInstance(dummy_data, list)
        self.assertGreater(len(dummy_data), 0)
        
        # 最初のアイテムの構造をチェック
        first_item = dummy_data[0]
        required_fields = [
            'platform', 'video_id', 'title', 'view_count', 'like_count',
            'account_username', 'viral_score', 'collected_at'
        ]
        
        for field in required_fields:
            self.assertIn(field, first_item)
        
        self.assertEqual(first_item['platform'], 'TikTok')
        self.assertIsInstance(first_item['viral_score'], float)
        self.assertGreaterEqual(first_item['viral_score'], 0)
        self.assertLessEqual(first_item['viral_score'], 10)
    
    def test_dummy_twitter_data_generation(self):
        """Twitterダミーデータ生成テスト"""
        tool = TikTokResearchTool(self.test_config_path)
        dummy_data = tool._generate_dummy_twitter_data()
        
        self.assertIsInstance(dummy_data, list)
        self.assertGreater(len(dummy_data), 0)
        
        # 最初のアイテムの構造をチェック
        first_item = dummy_data[0]
        required_fields = [
            'platform', 'tweet_id', 'text', 'retweet_count', 'like_count',
            'account_username', 'viral_score', 'collected_at'
        ]
        
        for field in required_fields:
            self.assertIn(field, first_item)
        
        self.assertEqual(first_item['platform'], 'Twitter')
        self.assertIsInstance(first_item['viral_score'], float)
        self.assertGreaterEqual(first_item['viral_score'], 0)
        self.assertLessEqual(first_item['viral_score'], 10)
    
    def test_tiktok_video_filtering(self):
        """TikTok動画フィルタリングテスト"""
        tool = TikTokResearchTool(self.test_config_path)
        
        # テスト用動画データ
        test_videos = [
            {
                'account_verified': True,  # 認証済み（除外される）
                'account_post_count': 1,
                'created_time': datetime.now() - timedelta(hours=12)
            },
            {
                'account_verified': False,
                'account_post_count': 10,  # 投稿数が多い（除外される）
                'created_time': datetime.now() - timedelta(hours=12)
            },
            {
                'account_verified': False,
                'account_post_count': 1,
                'created_time': datetime.now() - timedelta(hours=30)  # 24時間以上前（除外される）
            },
            {
                'account_verified': False,
                'account_post_count': 1,
                'created_time': datetime.now() - timedelta(hours=12)  # 有効
            }
        ]
        
        filtered = tool._filter_tiktok_videos(test_videos, True, 5)
        
        # 1件のみが残るはず
        self.assertEqual(len(filtered), 1)
        self.assertFalse(filtered[0]['account_verified'])
        self.assertLessEqual(filtered[0]['account_post_count'], 5)
    
    def test_twitter_post_filtering(self):
        """Twitter投稿フィルタリングテスト"""
        tool = TikTokResearchTool(self.test_config_path)
        
        # テスト用投稿データ
        test_posts = [
            {
                'account_follower_count': 10000,  # フォロワー数が多い（除外される）
                'created_time': datetime.now() - timedelta(hours=12),
                'video_url': 'https://example.com/video1'
            },
            {
                'account_follower_count': 500,
                'created_time': datetime.now() - timedelta(hours=30),  # 24時間以上前（除外される）
                'video_url': 'https://example.com/video2'
            },
            {
                'account_follower_count': 500,
                'created_time': datetime.now() - timedelta(hours=12),
                'video_url': None  # 動画なし（除外される）
            },
            {
                'account_follower_count': 500,
                'created_time': datetime.now() - timedelta(hours=12),
                'video_url': 'https://example.com/video3'  # 有効
            }
        ]
        
        filtered = tool._filter_twitter_posts(test_posts, 1000)
        
        # 1件のみが残るはず
        self.assertEqual(len(filtered), 1)
        self.assertLessEqual(filtered[0]['account_follower_count'], 1000)
        self.assertIsNotNone(filtered[0]['video_url'])
    
    def test_duplicate_removal(self):
        """重複除去テスト"""
        tool = TikTokResearchTool(self.test_config_path)
        
        test_items = [
            {'video_id': 'video1', 'title': 'Video 1'},
            {'video_id': 'video2', 'title': 'Video 2'},
            {'video_id': 'video1', 'title': 'Video 1 Duplicate'},  # 重複
            {'video_id': 'video3', 'title': 'Video 3'},
        ]
        
        unique_items = tool._remove_duplicates(test_items, 'video_id')
        
        # 3件のユニークなアイテムが残るはず
        self.assertEqual(len(unique_items), 3)
        
        # IDの重複がないことを確認
        ids = [item['video_id'] for item in unique_items]
        self.assertEqual(len(ids), len(set(ids)))
    
    def test_csv_save(self):
        """CSV保存テスト"""
        tool = TikTokResearchTool(self.test_config_path)
        
        test_data = [
            {
                'platform': 'TikTok',
                'video_id': 'test1',
                'title': 'Test Video 1',
                'view_count': 1000000,
                'viral_score': 8.5
            },
            {
                'platform': 'Twitter',
                'tweet_id': 'test2',
                'text': 'Test Tweet 1',
                'retweet_count': 5000,
                'viral_score': 7.2
            }
        ]
        
        csv_path = os.path.join(self.test_dir, 'test_output.csv')
        
        # 現在のディレクトリを一時的に変更
        original_cwd = os.getcwd()
        os.chdir(self.test_dir)
        
        try:
            tool.save_to_csv(test_data, 'test_output.csv')
            
            # ファイルが作成されたことを確認
            self.assertTrue(os.path.exists(csv_path))
            
            # CSVの内容を確認
            df = pd.read_csv(csv_path)
            self.assertEqual(len(df), 2)
            self.assertIn('platform', df.columns)
            self.assertIn('viral_score', df.columns)
            
        finally:
            os.chdir(original_cwd)
    
    def test_column_name_translation(self):
        """列名翻訳テスト"""
        tool = TikTokResearchTool(self.test_config_path)
        
        test_cases = [
            ('platform', 'プラットフォーム'),
            ('viral_score', 'バイラル度スコア'),
            ('view_count', '再生数'),
            ('unknown_column', 'unknown_column')  # 未知の列名はそのまま
        ]
        
        for english, japanese in test_cases:
            result = tool._translate_column_name(english)
            self.assertEqual(result, japanese)
    
    @patch('main.TikTokResearchTool._setup_google_sheets')
    def test_initialization_without_google_sheets(self, mock_setup):
        """Google Sheets無しでの初期化テスト"""
        mock_setup.return_value = None
        
        tool = TikTokResearchTool(self.test_config_path)
        
        self.assertIsNotNone(tool.config)
        self.assertIsNotNone(tool.session)
        mock_setup.assert_called_once()
    
    def test_print_summary(self):
        """サマリー表示テスト"""
        tool = TikTokResearchTool(self.test_config_path)
        
        test_data = [
            {
                'platform': 'TikTok',
                'view_count': 1000000,
                'viral_score': 8.5,
                'title': 'Test TikTok Video'
            },
            {
                'platform': 'Twitter',
                'retweet_count': 5000,
                'viral_score': 7.2,
                'text': 'Test Twitter Post'
            }
        ]
        
        # 例外が発生しないことを確認
        try:
            tool._print_summary(test_data)
        except Exception as e:
            self.fail(f"_print_summary raised an exception: {e}")

class TestAPIIntegration(unittest.TestCase):
    """API統合テスト"""
    
    def setUp(self):
        """テスト前の準備"""
        self.test_dir = tempfile.mkdtemp()
        self.test_config_path = os.path.join(self.test_dir, 'test_config.json')
        
        self.test_config = {
            "collect_tiktok": True,
            "collect_twitter": True,
            "rapidapi_key": "test_key",
            "twitter_bearer_token": "test_token",
            "tiktok_filters": {"min_views": 100000},
            "twitter_filters": {"min_retweets": 100},
            "search_queries": {"tiktok": ["test"]},
            "google_sheets": {"spreadsheet_id": "test_id"}
        }
        
        with open(self.test_config_path, 'w', encoding='utf-8') as f:
            json.dump(self.test_config, f)
    
    def tearDown(self):
        """テスト後のクリーンアップ"""
        shutil.rmtree(self.test_dir)
    
    @patch('requests.Session.get')
    def test_tiktok_api_error_handling(self, mock_get):
        """TikTok API エラーハンドリングテスト"""
        # APIエラーをシミュレート
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("API Error")
        mock_get.return_value = mock_response
        
        tool = TikTokResearchTool(self.test_config_path)
        result = tool._search_tiktok_by_keyword("test", "test_key", 100000)
        
        # エラー時は空のリストが返されることを確認
        self.assertEqual(result, [])
    
    @patch('requests.Session.get')
    def test_twitter_api_error_handling(self, mock_get):
        """Twitter API エラーハンドリングテスト"""
        # APIエラーをシミュレート
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = Exception("API Error")
        mock_get.return_value = mock_response
        
        tool = TikTokResearchTool(self.test_config_path)
        result = tool._search_twitter_posts("test_token", 100)
        
        # エラー時は空のリストが返されることを確認
        self.assertEqual(result, [])

class TestDataValidation(unittest.TestCase):
    """データ検証テスト"""
    
    def test_tiktok_data_structure(self):
        """TikTokデータ構造テスト"""
        # ダミーデータの構造を検証
        from main import TikTokResearchTool
        
        config_path = 'config.json'  # 既存の設定ファイルを使用
        tool = TikTokResearchTool(config_path)
        dummy_data = tool._generate_dummy_tiktok_data()
        
        required_fields = [
            'platform', 'video_id', 'title', 'description', 'view_count',
            'like_count', 'comment_count', 'share_count', 'duration',
            'created_time', 'video_url', 'thumbnail_url', 'hashtags',
            'music_title', 'account_username', 'account_display_name',
            'account_follower_count', 'account_post_count', 'account_verified',
            'viral_score', 'collected_at'
        ]
        
        for item in dummy_data:
            for field in required_fields:
                self.assertIn(field, item, f"Field '{field}' missing in TikTok data")
    
    def test_twitter_data_structure(self):
        """Twitterデータ構造テスト"""
        from main import TikTokResearchTool
        
        config_path = 'config.json'
        tool = TikTokResearchTool(config_path)
        dummy_data = tool._generate_dummy_twitter_data()
        
        required_fields = [
            'platform', 'tweet_id', 'text', 'retweet_count', 'like_count',
            'reply_count', 'quote_count', 'created_time', 'account_username',
            'account_display_name', 'account_follower_count', 'account_verified',
            'viral_score', 'collected_at'
        ]
        
        for item in dummy_data:
            for field in required_fields:
                self.assertIn(field, item, f"Field '{field}' missing in Twitter data")

def run_performance_test():
    """パフォーマンステスト"""
    print("🚀 パフォーマンステストを実行中...")
    
    import time
    from main import TikTokResearchTool
    
    start_time = time.time()
    
    # ダミーデータでの実行時間を測定
    tool = TikTokResearchTool('config.json')
    
    # TikTokデータ生成
    tiktok_start = time.time()
    tiktok_data = tool._generate_dummy_tiktok_data()
    tiktok_time = time.time() - tiktok_start
    
    # Twitterデータ生成
    twitter_start = time.time()
    twitter_data = tool._generate_dummy_twitter_data()
    twitter_time = time.time() - twitter_start
    
    # CSV保存
    csv_start = time.time()
    all_data = tiktok_data + twitter_data
    tool.save_to_csv(all_data, 'performance_test.csv')
    csv_time = time.time() - csv_start
    
    total_time = time.time() - start_time
    
    print(f"📊 パフォーマンステスト結果:")
    print(f"  TikTokデータ生成: {tiktok_time:.3f}秒")
    print(f"  Twitterデータ生成: {twitter_time:.3f}秒")
    print(f"  CSV保存: {csv_time:.3f}秒")
    print(f"  合計実行時間: {total_time:.3f}秒")
    
    # パフォーマンス基準のチェック
    if total_time < 5.0:
        print("✅ パフォーマンステスト合格")
    else:
        print("⚠️ パフォーマンスが基準を下回っています")
    
    # テストファイルをクリーンアップ
    if os.path.exists('performance_test.csv'):
        os.remove('performance_test.csv')

def main():
    """メイン関数"""
    print("🧪 TikTokリサーチツール - 包括的テストスイート")
    print("=" * 60)
    
    # 単体テストの実行
    print("\n1️⃣ 単体テストを実行中...")
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # パフォーマンステストの実行
    print("\n2️⃣ パフォーマンステストを実行中...")
    run_performance_test()
    
    print("\n✅ 全てのテストが完了しました！")

if __name__ == '__main__':
    main()

