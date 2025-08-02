#!/usr/bin/env python3
"""
TikTok Research Tool - シンプル版
バイラルコンテンツを収集してGoogleスプレッドシートに出力

使用方法:
    python main.py --config config.json
    python main.py --help
"""

import argparse
import json
import logging
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional

import pandas as pd
import requests
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pickle

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tiktok_research.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class TikTokResearchTool:
    """TikTokリサーチツールのメインクラス"""
    
    def __init__(self, config_path: str):
        """
        初期化
        
        Args:
            config_path: 設定ファイルのパス
        """
        self.config = self._load_config(config_path)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'TikTokResearchTool/1.0'
        })
        
        # Google Sheets API設定
        self.sheets_service = None
        self._setup_google_sheets()
        
        logger.info("TikTokリサーチツールを初期化しました")
    
    def _load_config(self, config_path: str) -> Dict:
        """設定ファイルを読み込み"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            logger.info(f"設定ファイルを読み込みました: {config_path}")
            return config
        except FileNotFoundError:
            logger.error(f"設定ファイルが見つかりません: {config_path}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            logger.error(f"設定ファイルの形式が正しくありません: {e}")
            sys.exit(1)
    
    def _setup_google_sheets(self):
        """Google Sheets APIの設定"""
        try:
            SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
            creds = None
            
            # 既存の認証情報を確認
            if os.path.exists('token.pickle'):
                with open('token.pickle', 'rb') as token:
                    creds = pickle.load(token)
            
            # 認証情報が無効または存在しない場合
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    # credentials.jsonファイルが必要
                    if not os.path.exists('credentials.json'):
                        logger.warning("credentials.jsonが見つかりません。Google Sheets連携は無効化されます")
                        return
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        'credentials.json', SCOPES)
                    creds = flow.run_local_server(port=0)
                
                # 認証情報を保存
                with open('token.pickle', 'wb') as token:
                    pickle.dump(creds, token)
            
            self.sheets_service = build('sheets', 'v4', credentials=creds)
            logger.info("Google Sheets APIの設定が完了しました")
            
        except Exception as e:
            logger.warning(f"Google Sheets API設定エラー: {e}")
            logger.warning("Google Sheets連携は無効化されます")
    
    def collect_tiktok_data(self) -> List[Dict]:
        """TikTokデータを収集"""
        logger.info("TikTokデータ収集を開始します")
        
        filters = self.config.get('tiktok_filters', {})
        min_views = filters.get('min_views', 500000)
        exclude_verified = filters.get('exclude_verified', True)
        max_account_posts = filters.get('max_account_posts', 1)
        
        # RapidAPI設定
        rapidapi_key = self.config.get('rapidapi_key')
        if not rapidapi_key or rapidapi_key == "YOUR_RAPIDAPI_KEY_HERE":
            logger.warning("RapidAPIキーが設定されていません。ダミーデータを生成します")
            return self._generate_dummy_tiktok_data()
        
        # 検索クエリ
        search_queries = self.config.get('search_queries', {}).get('tiktok', [
            "viral", "trending", "fyp", "料理", "レシピ", "ダンス"
        ])
        
        all_videos = []
        
        for query in search_queries:
            try:
                videos = self._search_tiktok_by_keyword(query, rapidapi_key, min_views)
                filtered_videos = self._filter_tiktok_videos(
                    videos, exclude_verified, max_account_posts
                )
                all_videos.extend(filtered_videos)
                
                logger.info(f"キーワード '{query}': {len(filtered_videos)}件の動画を収集")
                
                # API制限を考慮した待機
                import time
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"TikTok検索エラー ({query}): {e}")
                continue
        
        # 重複除去
        unique_videos = self._remove_duplicates(all_videos, 'video_id')
        
        logger.info(f"TikTokデータ収集完了: {len(unique_videos)}件")
        return unique_videos
    
    def _search_tiktok_by_keyword(self, keyword: str, api_key: str, min_views: int) -> List[Dict]:
        """キーワードでTikTok動画を検索"""
        try:
            url = "https://tiktok-api23.p.rapidapi.com/api/search/video"
            headers = {
                'X-RapidAPI-Key': api_key,
                'X-RapidAPI-Host': 'tiktok-api23.p.rapidapi.com'
            }
            params = {
                'keywords': keyword,
                'count': 50,
                'cursor': 0
            }
            
            response = self.session.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            videos = []
            
            if 'data' in data and 'videos' in data['data']:
                for video_data in data['data']['videos']:
                    video = self._parse_tiktok_video(video_data)
                    if video and video['view_count'] >= min_views:
                        videos.append(video)
            
            return videos
            
        except Exception as e:
            logger.error(f"TikTok API呼び出しエラー: {e}")
            return []
    
    def _parse_tiktok_video(self, video_data: Dict) -> Optional[Dict]:
        """TikTok動画データをパース"""
        try:
            stats = video_data.get('stats', {})
            author = video_data.get('author', {})
            author_stats = video_data.get('authorStats', {})
            
            # バイラル度スコアの計算
            view_count = stats.get('playCount', 0)
            like_count = stats.get('diggCount', 0)
            comment_count = stats.get('commentCount', 0)
            share_count = stats.get('shareCount', 0)
            
            engagement_rate = (like_count + comment_count + share_count) / max(view_count, 1)
            viral_score = min(10.0, engagement_rate * 100 + view_count / 100000)
            
            return {
                'platform': 'TikTok',
                'video_id': video_data.get('id', ''),
                'title': video_data.get('desc', ''),
                'description': video_data.get('desc', ''),
                'view_count': view_count,
                'like_count': like_count,
                'comment_count': comment_count,
                'share_count': share_count,
                'duration': video_data.get('video', {}).get('duration', 0),
                'created_time': datetime.fromtimestamp(video_data.get('createTime', 0)),
                'video_url': video_data.get('video', {}).get('playAddr', ''),
                'thumbnail_url': video_data.get('video', {}).get('cover', ''),
                'hashtags': ', '.join([tag.get('hashtagName', '') for tag in video_data.get('challenges', [])]),
                'music_title': video_data.get('music', {}).get('title', ''),
                'account_username': author.get('uniqueId', ''),
                'account_display_name': author.get('nickname', ''),
                'account_follower_count': author_stats.get('followerCount', 0),
                'account_post_count': author_stats.get('videoCount', 0),
                'account_verified': author.get('verified', False),
                'viral_score': round(viral_score, 2),
                'collected_at': datetime.now()
            }
        except Exception as e:
            logger.error(f"TikTok動画データパースエラー: {e}")
            return None
    
    def collect_twitter_data(self) -> List[Dict]:
        """Twitterデータを収集"""
        logger.info("Twitterデータ収集を開始します")
        
        bearer_token = self.config.get('twitter_bearer_token')
        if not bearer_token or bearer_token == "YOUR_TWITTER_BEARER_TOKEN_HERE":
            logger.warning("Twitter Bearer Tokenが設定されていません。ダミーデータを生成します")
            return self._generate_dummy_twitter_data()
        
        filters = self.config.get('twitter_filters', {})
        min_retweets = filters.get('min_retweets', 1000)
        max_followers = filters.get('max_followers', 1000)
        
        try:
            posts = self._search_twitter_posts(bearer_token, min_retweets)
            filtered_posts = self._filter_twitter_posts(posts, max_followers)
            
            logger.info(f"Twitterデータ収集完了: {len(filtered_posts)}件")
            return filtered_posts
            
        except Exception as e:
            logger.error(f"Twitterデータ収集エラー: {e}")
            return self._generate_dummy_twitter_data()
    
    def _search_twitter_posts(self, bearer_token: str, min_retweets: int) -> List[Dict]:
        """Twitter投稿を検索"""
        try:
            url = "https://api.twitter.com/2/tweets/search/recent"
            headers = {
                'Authorization': f'Bearer {bearer_token}'
            }
            params = {
                'query': 'has:videos -is:retweet',
                'max_results': 100,
                'tweet.fields': 'created_at,public_metrics,attachments',
                'user.fields': 'public_metrics,verified',
                'expansions': 'author_id'
            }
            
            response = self.session.get(url, headers=headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            posts = []
            
            if 'data' in data:
                users = {user['id']: user for user in data.get('includes', {}).get('users', [])}
                
                for tweet_data in data['data']:
                    post = self._parse_twitter_post(tweet_data, users)
                    if post and post['retweet_count'] >= min_retweets:
                        posts.append(post)
            
            return posts
            
        except Exception as e:
            logger.error(f"Twitter API呼び出しエラー: {e}")
            return []
    
    def _parse_twitter_post(self, tweet_data: Dict, users: Dict) -> Optional[Dict]:
        """Twitter投稿データをパース"""
        try:
            author_id = tweet_data.get('author_id')
            author = users.get(author_id, {})
            metrics = tweet_data.get('public_metrics', {})
            
            # バイラル度スコアの計算
            retweet_count = metrics.get('retweet_count', 0)
            like_count = metrics.get('like_count', 0)
            reply_count = metrics.get('reply_count', 0)
            quote_count = metrics.get('quote_count', 0)
            
            follower_count = author.get('public_metrics', {}).get('followers_count', 1)
            engagement_ratio = (retweet_count + like_count + reply_count + quote_count) / max(follower_count, 1)
            viral_score = min(10.0, engagement_ratio * 1000 + (retweet_count + like_count) / 1000)
            
            return {
                'platform': 'Twitter',
                'tweet_id': tweet_data.get('id', ''),
                'text': tweet_data.get('text', ''),
                'retweet_count': retweet_count,
                'like_count': like_count,
                'reply_count': reply_count,
                'quote_count': quote_count,
                'created_time': datetime.fromisoformat(tweet_data.get('created_at', '').replace('Z', '+00:00')),
                'account_username': author.get('username', ''),
                'account_display_name': author.get('name', ''),
                'account_follower_count': follower_count,
                'account_verified': author.get('verified', False),
                'viral_score': round(viral_score, 2),
                'collected_at': datetime.now()
            }
        except Exception as e:
            logger.error(f"Twitter投稿データパースエラー: {e}")
            return None
    
    def _filter_tiktok_videos(self, videos: List[Dict], exclude_verified: bool, max_account_posts: int) -> List[Dict]:
        """TikTok動画をフィルタリング"""
        filtered = []
        
        for video in videos:
            # 認証済みアカウントの除外
            if exclude_verified and video.get('account_verified', False):
                continue
            
            # 投稿数制限
            if video.get('account_post_count', 0) > max_account_posts:
                continue
            
            # 24時間以内の投稿チェック
            created_time = video.get('created_time')
            if created_time:
                hours_ago = (datetime.now() - created_time).total_seconds() / 3600
                if hours_ago > 24:
                    continue
            
            filtered.append(video)
        
        return filtered
    
    def _filter_twitter_posts(self, posts: List[Dict], max_followers: int) -> List[Dict]:
        """Twitter投稿をフィルタリング"""
        filtered = []
        
        for post in posts:
            # フォロワー数制限
            if post.get('account_follower_count', 0) > max_followers:
                continue
            
            # 24時間以内の投稿チェック
            created_time = post.get('created_time')
            if created_time:
                hours_ago = (datetime.now() - created_time).total_seconds() / 3600
                if hours_ago > 24:
                    continue
            
            # 動画付き投稿のみ（video_urlが存在する場合）
            video_url = post.get('video_url')
            if video_url is None or video_url == '':
                continue
            
            filtered.append(post)
        
        return filtered
    
    def _remove_duplicates(self, items: List[Dict], id_field: str) -> List[Dict]:
        """重複アイテムを除去"""
        seen_ids = set()
        unique_items = []
        
        for item in items:
            item_id = item.get(id_field)
            if item_id and item_id not in seen_ids:
                seen_ids.add(item_id)
                unique_items.append(item)
        
        return unique_items
    
    def _generate_dummy_tiktok_data(self) -> List[Dict]:
        """ダミーTikTokデータを生成"""
        import random
        
        dummy_data = []
        keywords = ["料理", "ダンス", "歌", "コメディ", "ライフハック"]
        
        for i in range(8):
            keyword = random.choice(keywords)
            dummy_data.append({
                'platform': 'TikTok',
                'video_id': f'dummy_tiktok_{i}',
                'title': f'{keyword}に関するバイラル動画 #{i+1}',
                'description': f'#{keyword} #viral #fyp テスト用のダミーデータです',
                'view_count': random.randint(500000, 2000000),
                'like_count': random.randint(10000, 100000),
                'comment_count': random.randint(1000, 10000),
                'share_count': random.randint(500, 5000),
                'duration': random.randint(15, 60),
                'created_time': datetime.now() - timedelta(hours=random.randint(1, 23)),
                'video_url': f'https://example.com/tiktok_video_{i}',
                'thumbnail_url': f'https://example.com/tiktok_thumb_{i}',
                'hashtags': f'{keyword}, viral, fyp',
                'music_title': f'音楽 {i+1}',
                'account_username': f'user_{keyword}_{i}',
                'account_display_name': f'{keyword}ユーザー {i+1}',
                'account_follower_count': random.randint(100, 5000),
                'account_post_count': 1,
                'account_verified': False,
                'viral_score': round(random.uniform(6.0, 9.5), 2),
                'collected_at': datetime.now()
            })
        
        return dummy_data
    
    def _generate_dummy_twitter_data(self) -> List[Dict]:
        """ダミーTwitterデータを生成"""
        import random
        
        dummy_data = []
        
        for i in range(5):
            dummy_data.append({
                'platform': 'Twitter',
                'tweet_id': f'dummy_twitter_{i}',
                'text': f'バイラル動画投稿 #{i+1} #viral #video テスト用のダミーデータです',
                'retweet_count': random.randint(1000, 10000),
                'like_count': random.randint(5000, 50000),
                'reply_count': random.randint(100, 1000),
                'quote_count': random.randint(50, 500),
                'created_time': datetime.now() - timedelta(hours=random.randint(1, 23)),
                'account_username': f'twitter_user_{i}',
                'account_display_name': f'Twitterユーザー {i+1}',
                'account_follower_count': random.randint(500, 1000),
                'account_verified': False,
                'viral_score': round(random.uniform(5.0, 8.5), 2),
                'collected_at': datetime.now()
            })
        
        return dummy_data
    
    def save_to_csv(self, data: List[Dict], filename: str):
        """データをCSVファイルに保存"""
        if not data:
            logger.warning("保存するデータがありません")
            return
        
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        logger.info(f"データをCSVファイルに保存しました: {filename}")
    
    def save_to_google_sheets(self, data: List[Dict], spreadsheet_id: str, sheet_name: str = 'TikTokリサーチ結果'):
        """データをGoogleスプレッドシートに保存"""
        if not self.sheets_service:
            logger.warning("Google Sheets APIが設定されていません")
            return
        
        if not data:
            logger.warning("保存するデータがありません")
            return
        
        try:
            # データフレームに変換
            df = pd.DataFrame(data)
            
            # 列の順序を調整
            column_order = [
                'platform', 'viral_score', 'view_count', 'like_count', 'comment_count', 'share_count',
                'retweet_count', 'reply_count', 'quote_count',
                'title', 'text', 'description', 'hashtags',
                'account_username', 'account_display_name', 'account_follower_count', 'account_verified',
                'created_time', 'video_url', 'collected_at'
            ]
            
            # 存在する列のみを選択
            available_columns = [col for col in column_order if col in df.columns]
            df = df[available_columns]
            
            # 日時フォーマットの調整
            for col in ['created_time', 'collected_at']:
                if col in df.columns:
                    df[col] = df[col].dt.strftime('%Y-%m-%d %H:%M:%S')
            
            # ヘッダーとデータを準備
            headers = [self._translate_column_name(col) for col in df.columns]
            values = [headers] + df.values.tolist()
            
            # シートをクリアして新しいデータを書き込み
            range_name = f'{sheet_name}!A1'
            
            # シートの存在確認と作成
            self._ensure_sheet_exists(spreadsheet_id, sheet_name)
            
            # データをクリア
            self.sheets_service.spreadsheets().values().clear(
                spreadsheetId=spreadsheet_id,
                range=f'{sheet_name}!A:Z'
            ).execute()
            
            # 新しいデータを書き込み
            body = {
                'values': values
            }
            
            result = self.sheets_service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                body=body
            ).execute()
            
            logger.info(f"Googleスプレッドシートに{len(data)}件のデータを保存しました")
            logger.info(f"スプレッドシートURL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
            
        except Exception as e:
            logger.error(f"Googleスプレッドシート保存エラー: {e}")
    
    def _ensure_sheet_exists(self, spreadsheet_id: str, sheet_name: str):
        """シートの存在確認と作成"""
        try:
            # 既存のシート一覧を取得
            spreadsheet = self.sheets_service.spreadsheets().get(
                spreadsheetId=spreadsheet_id
            ).execute()
            
            sheet_names = [sheet['properties']['title'] for sheet in spreadsheet['sheets']]
            
            if sheet_name not in sheet_names:
                # シートを作成
                body = {
                    'requests': [{
                        'addSheet': {
                            'properties': {
                                'title': sheet_name
                            }
                        }
                    }]
                }
                
                self.sheets_service.spreadsheets().batchUpdate(
                    spreadsheetId=spreadsheet_id,
                    body=body
                ).execute()
                
                logger.info(f"新しいシート '{sheet_name}' を作成しました")
                
        except Exception as e:
            logger.error(f"シート作成エラー: {e}")
    
    def _translate_column_name(self, col_name: str) -> str:
        """列名を日本語に翻訳"""
        translations = {
            'platform': 'プラットフォーム',
            'viral_score': 'バイラル度スコア',
            'view_count': '再生数',
            'like_count': 'いいね数',
            'comment_count': 'コメント数',
            'share_count': 'シェア数',
            'retweet_count': 'リツイート数',
            'reply_count': 'リプライ数',
            'quote_count': '引用数',
            'title': 'タイトル',
            'text': 'テキスト',
            'description': '説明',
            'hashtags': 'ハッシュタグ',
            'account_username': 'アカウント名',
            'account_display_name': '表示名',
            'account_follower_count': 'フォロワー数',
            'account_verified': '認証済み',
            'created_time': '投稿日時',
            'video_url': '動画URL',
            'collected_at': '収集日時'
        }
        return translations.get(col_name, col_name)
    
    def run(self):
        """メイン実行処理"""
        logger.info("TikTokリサーチツールを開始します")
        
        try:
            all_data = []
            
            # TikTokデータ収集
            if self.config.get('collect_tiktok', True):
                tiktok_data = self.collect_tiktok_data()
                all_data.extend(tiktok_data)
            
            # Twitterデータ収集
            if self.config.get('collect_twitter', True):
                twitter_data = self.collect_twitter_data()
                all_data.extend(twitter_data)
            
            if not all_data:
                logger.warning("収集されたデータがありません")
                return
            
            # バイラル度スコアでソート
            all_data.sort(key=lambda x: x.get('viral_score', 0), reverse=True)
            
            # 結果の保存
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # CSVファイルに保存
            csv_filename = f'tiktok_research_results_{timestamp}.csv'
            self.save_to_csv(all_data, csv_filename)
            
            # Googleスプレッドシートに保存
            spreadsheet_id = self.config.get('google_sheets', {}).get('spreadsheet_id')
            if spreadsheet_id:
                sheet_name = f'リサーチ結果_{timestamp}'
                self.save_to_google_sheets(all_data, spreadsheet_id, sheet_name)
            
            # 結果サマリーの表示
            self._print_summary(all_data)
            
            logger.info("TikTokリサーチツールが正常に完了しました")
            
        except Exception as e:
            logger.error(f"実行エラー: {e}")
            sys.exit(1)
    
    def _print_summary(self, data: List[Dict]):
        """結果サマリーを表示"""
        if not data:
            return
        
        tiktok_data = [item for item in data if item.get('platform') == 'TikTok']
        twitter_data = [item for item in data if item.get('platform') == 'Twitter']
        
        print("\n" + "="*60)
        print("📊 TikTokリサーチ結果サマリー")
        print("="*60)
        print(f"📱 TikTok動画: {len(tiktok_data)}件")
        print(f"🐦 Twitter投稿: {len(twitter_data)}件")
        print(f"📈 合計: {len(data)}件")
        
        if tiktok_data:
            avg_views = sum(item.get('view_count', 0) for item in tiktok_data) / len(tiktok_data)
            max_views = max(item.get('view_count', 0) for item in tiktok_data)
            print(f"📊 TikTok平均再生数: {avg_views:,.0f}")
            print(f"🔥 TikTok最高再生数: {max_views:,.0f}")
        
        if twitter_data:
            avg_retweets = sum(item.get('retweet_count', 0) for item in twitter_data) / len(twitter_data)
            max_retweets = max(item.get('retweet_count', 0) for item in twitter_data)
            print(f"📊 Twitter平均リツイート数: {avg_retweets:,.0f}")
            print(f"🔥 Twitter最高リツイート数: {max_retweets:,.0f}")
        
        print("\n🏆 トップ5バイラルコンテンツ:")
        for i, item in enumerate(data[:5], 1):
            platform = item.get('platform', '')
            score = item.get('viral_score', 0)
            title = item.get('title') or item.get('text', '')[:50]
            print(f"{i}. [{platform}] スコア: {score} - {title}...")
        
        print("="*60)


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        description='TikTokリサーチツール - バイラルコンテンツを収集してGoogleスプレッドシートに出力'
    )
    parser.add_argument(
        '--config',
        default='config.json',
        help='設定ファイルのパス (デフォルト: config.json)'
    )
    parser.add_argument(
        '--create-config',
        action='store_true',
        help='サンプル設定ファイルを作成'
    )
    
    args = parser.parse_args()
    
    if args.create_config:
        create_sample_config()
        return
    
    # ツールの実行
    tool = TikTokResearchTool(args.config)
    tool.run()


def create_sample_config():
    """サンプル設定ファイルを作成"""
    sample_config = {
        "collect_tiktok": True,
        "collect_twitter": True,
        "rapidapi_key": "YOUR_RAPIDAPI_KEY_HERE",
        "twitter_bearer_token": "YOUR_TWITTER_BEARER_TOKEN_HERE",
        "tiktok_filters": {
            "min_views": 500000,
            "exclude_verified": True,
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
            "spreadsheet_id": "YOUR_SPREADSHEET_ID_HERE"
        }
    }
    
    with open('config.json', 'w', encoding='utf-8') as f:
        json.dump(sample_config, f, indent=2, ensure_ascii=False)
    
    print("✅ サンプル設定ファイル 'config.json' を作成しました")
    print("📝 設定ファイルを編集してAPIキーとスプレッドシートIDを設定してください")


if __name__ == '__main__':
    main()

