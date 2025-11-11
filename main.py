import duckdb
import pandas as pd
import re
from datetime import datetime

def parse_log_entry(entry):
    """access.logの1行をパースして辞書を返す"""
    log_pattern = re.compile(
        r'^(?P<ip_address>[\da-fA-F:.]+) - - \[(?P<timestamp_str>.*?)\] '
        r'"(?P<request>.*?)" (?P<status_code>\d+) (?P<size>\d+) '
        r'"(?P<user_agent>.*?)" '
        r'"(?P<country_code>.*?)" '
        r'"(?P<action>.*?)"
    match = log_pattern.match(entry)
    if match:
        data = match.groupdict()
        
        # リクエストからパスを抽出
        request_parts = data['request'].split()
        data['path'] = request_parts[1] if len(request_parts) > 1 else ''
        
        # タイムスタンプ文字列をdatetimeオブジェクトに変換
        # フォーマット例: 10/Oct/2023:10:00:00 +0000
        try:
            # タイムゾーン情報を無視してパース
            dt_object = datetime.strptime(data['timestamp_str'].split(' ')[0], '%d/%b/%Y:%H:%M:%S')
            data['timestamp'] = dt_object.date() # 日付部分のみを格納
        except ValueError:
            data['timestamp'] = None # パース失敗時はNone
            
        return data
    return None

def analyze_access_log(log_file_path="access.log"):
    """
    access.logを分析し、4つのDataFrameを返す。
    1. 元ログのDataFrame
    2. 国別アクセス数
    3. パス別アクセス数
    4. 日別アクセス数
    """
    parsed_logs = []
    try:
        with open(log_file_path, 'r') as f:
            for line in f:
                parsed_data = parse_log_entry(line.strip())
                if parsed_data:
                    parsed_logs.append(parsed_data)
    except FileNotFoundError:
        print(f"Error: Log file not found at {log_file_path}")
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    if not parsed_logs:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    # パースできなかったタイムスタンプを持つログを除外
    valid_logs = [log for log in parsed_logs if log['timestamp'] is not None]
    if not valid_logs:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    df = pd.DataFrame(valid_logs)

    con = duckdb.connect(database=':memory:')
    con.register('logs_df', df)
    
    # 国別アクセス数を集計
    country_counts = con.execute('''
        SELECT country_code, COUNT(*) AS access_count
        FROM logs_df
        GROUP BY country_code
        ORDER BY access_count DESC
    ''').fetchdf()
    
    # パス別アクセス数を集計
    path_counts = con.execute('''
        SELECT path, COUNT(*) AS access_count
        FROM logs_df
        GROUP BY path
        ORDER BY access_count DESC
    ''').fetchdf()
    
    # 日別アクセス数を集計
    daily_counts = con.execute('''
        SELECT timestamp AS date, COUNT(*) AS access_count
        FROM logs_df
        GROUP BY date
        ORDER BY date
    ''').fetchdf()

    return df, country_counts, path_counts, daily_counts

    )
    match = log_pattern.match(entry)
    if match:
        data = match.groupdict()
        
        # リクエストからパスを抽出
        request_parts = data['request'].split()
        data['path'] = request_parts[1] if len(request_parts) > 1 else ''
        
        # タイムスタンプ文字列をdatetimeオブジェクトに変換
        # フォーマット例: 10/Oct/2023:10:00:00 +0000
        try:
            # タイムゾーン情報を無視してパース
            dt_object = datetime.strptime(data['timestamp_str'].split(' ')[0], '%d/%b/%Y:%H:%M:%S')
            data['timestamp'] = dt_object.date() # 日付部分のみを格納
        except ValueError:
            data['timestamp'] = None # パース失敗時はNone
            
        return data
    return None

def analyze_access_log(log_file_path="access.log"):
    """
    access.logを分析し、4つのDataFrameを返す。
    1. 元ログのDataFrame
    2. 国別アクセス数
    3. パス別アクセス数
    4. 日別アクセス数
    """
    parsed_logs = []
    try:
        with open(log_file_path, 'r') as f:
            for line in f:
                parsed_data = parse_log_entry(line.strip())
                if parsed_data:
                    parsed_logs.append(parsed_data)
    except FileNotFoundError:
        print(f"Error: Log file not found at {log_file_path}")
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    if not parsed_logs:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    # パースできなかったタイムスタンプを持つログを除外
    valid_logs = [log for log in parsed_logs if log['timestamp'] is not None]
    if not valid_logs:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    df = pd.DataFrame(valid_logs)

    con = duckdb.connect(database=':memory:')
    con.register('logs_df', df)
    
    # 国別アクセス数を集計
    country_counts = con.execute('''
        SELECT country_code, COUNT(*) AS access_count
        FROM logs_df
        GROUP BY country_code
        ORDER BY access_count DESC
    ''').fetchdf()
    
    # パス別アクセス数を集計
    path_counts = con.execute('''
        SELECT path, COUNT(*) AS access_count
        FROM logs_df
        GROUP BY path
        ORDER BY access_count DESC
    ''').fetchdf()
    
    # 日別アクセス数を集計
    daily_counts = con.execute('''
        SELECT timestamp AS date, COUNT(*) AS access_count
        FROM logs_df
        GROUP BY date
        ORDER BY date
    ''').fetchdf()

    return df, country_counts, path_counts, daily_counts
