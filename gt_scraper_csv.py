import webbrowser
import time
import os
import shutil
import copy
import re
import csv
import numpy as np
import sys
import json
import urllib
from datetime import datetime, timedelta
import requests

SESSION = None
def get_session():
    global SESSION
    if SESSION is None:
        SESSION = requests.Session()
    return SESSION

def get_buckets(start_date, end_date):
    start_date_dt = datetime.strptime(start_date, '%Y-%m-%d')
    end_date_dt = datetime.strptime(end_date, '%Y-%m-%d')

    bucket_limits = [start_date_dt]
    left_limit = start_date_dt
    while left_limit <= end_date_dt:
        new_limit = left_limit + timedelta(days=181)
        if new_limit < end_date_dt:
            bucket_limits.append(new_limit)
        left_limit = new_limit
    bucket_limits.append(end_date_dt)
    return bucket_limits

def get_data(bucket_start_date,bucket_end_date, keyword):
    bucket_start_date_printed = datetime.strftime(bucket_start_date, '%Y-%m-%d')
    bucket_end_date_printed = datetime.strftime(bucket_end_date, '%Y-%m-%d')
    time_formatted = bucket_start_date_printed + ' ' + bucket_end_date_printed

    req = {"comparisonItem":[{"keyword":keyword, "geo":geo, "time": time_formatted}], "category":category, "property":""}
    hl = "en-GB"
    tz = "-120"

    explore_URL = 'https://trends.google.com/trends/api/explore'
    params = {'hl': hl, 'tz': tz, 'req': json.dumps(req, separators=(',', ':'))}
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://trends.google.com/trends/explore',
    }

    # Use a session
    session = get_session()
    session.headers.update(headers)

    resp = session.get(explore_URL, params=params)
    print(f"Response Status: {resp.status_code}")
    if resp.status_code != 200:
        print("Response Content:", resp.text[:500]) # Print first 500 chars

    return resp.text

def get_token(response_text):
    try:
        return response_text.split('token":"')[1].split('","')[0]
    except:
        return None

def get_csv_request(response_text):
    try:
        return response_text.split('"widgets":')[1].split(',"lineAnno')[0].split('"request":')[1]       
    except:
        return None

def get_csv(response_text):
    request = get_csv_request(response_text)
    token = get_token(response_text)

    csv = requests.get('https://www.google.com/trends/api/widgetdata/multiline/csv?req={0}&token={1}&tz=-120'.format(request,token))
    return csv.text

def get_daily_frames(start_date, end_date, keyword, outputfile):

    bucket_list = get_buckets(start_date, end_date)
    frames = []
    for i in range(0,len(bucket_list) - 1):
        resp_text = get_data(bucket_list[i], bucket_list[i+1], keyword)
        frames.append((get_csv(resp_text)))

    file = open(outputfile, 'w')
    file.write(''.join(frames))
    file.close()

def get_weekly_frame(start_date, end_date, keyword, outputfile):

    if datetime.strptime(start_date, '%Y-%m-%d') > datetime.strptime(end_date, '%Y-%m-%d') - timedelta(days=180):
        print('No need to stitch; your time interval is short enough. ')
        return None
    else:
        resp_text = get_data(datetime.strptime(start_date, '%Y-%m-%d'), datetime.strptime(end_date, '%Y-%m-%d'), keyword)
        file = open(outputfile, 'w')
        file.write(get_csv(resp_text))
        file.close()

if __name__ == '__main__':
    start_date = sys.argv[1]
    end_date = sys.argv[2]
    outputfile = sys.argv[3]
    geo = ''
    category = 0
    keywords = '+'.join(sys.argv[4:])
    print('[g00gle tr3nd scrap3r]')
    print('|-> save file: ', outputfile)
    print('|-> keywords : ', ' '.join(sys.argv[4:]))
    print('|-> timerange: ', start_date, end_date)

    daily_frames = get_daily_frames(start_date, end_date, keywords, outputfile)
    # weekly_frame = get_weekly_frame(start_date, end_date, keywords, outputfile)

