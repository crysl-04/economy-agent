# -*- coding: utf-8 -*-
"""
工具函数模块
"""
import os
import json
from datetime import datetime
from config import DATA_DIR, CACHE_DIR


def ensure_dirs():
    """确保必要的目录存在"""
    for dir_path in [DATA_DIR, CACHE_DIR]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)


def save_json(data, filepath):
    """保存JSON数据到文件"""
    ensure_dirs()
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(filepath):
    """从文件加载JSON数据"""
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None


def format_date(date_str):
    """格式化日期字符串"""
    try:
        if isinstance(date_str, str):
            dt = datetime.strptime(date_str, '%Y-%m-%d')
            return dt.strftime('%Y-%m-%d')
        return date_str
    except:
        return date_str


def format_number(num, decimals=2):
    """格式化数字"""
    try:
        return round(float(num), decimals)
    except:
        return 0.0

