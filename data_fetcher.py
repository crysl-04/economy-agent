# -*- coding: utf-8 -*-
"""
基金数据获取模块
支持天天基金网和东方财富API
"""
import requests
import pandas as pd
import time
import hashlib
import os
from datetime import datetime, timedelta
from config import (
    TIANTIAN_API_BASE, EASTMONEY_API_BASE, 
    CACHE_EXPIRE_TIME, CACHE_DIR
)
from utils import ensure_dirs, save_json, load_json


class FundDataFetcher:
    """基金数据获取器"""
    
    def __init__(self):
        ensure_dirs()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def _get_cache_key(self, fund_code, data_type):
        """生成缓存键"""
        key = f"{fund_code}_{data_type}"
        return hashlib.md5(key.encode()).hexdigest()
    
    def _get_cache_path(self, cache_key):
        """获取缓存文件路径"""
        return os.path.join(CACHE_DIR, f"{cache_key}.json")
    
    def _is_cache_valid(self, cache_path):
        """检查缓存是否有效"""
        if not os.path.exists(cache_path):
            return False
        file_time = os.path.getmtime(cache_path)
        expire_time = time.time() - CACHE_EXPIRE_TIME
        return file_time > expire_time
    
    def _save_cache(self, cache_key, data):
        """保存缓存"""
        cache_path = self._get_cache_path(cache_key)
        cache_data = {
            'timestamp': time.time(),
            'data': data
        }
        save_json(cache_data, cache_path)
    
    def _load_cache(self, cache_key):
        """加载缓存"""
        cache_path = self._get_cache_path(cache_key)
        if self._is_cache_valid(cache_path):
            cache_data = load_json(cache_path)
            if cache_data:
                return cache_data.get('data')
        return None
    
    def fetch_fund_info(self, fund_code):
        """获取基金基本信息"""
        cache_key = self._get_cache_key(fund_code, 'info')
        cached = self._load_cache(cache_key)
        if cached:
            return cached
        
        try:
            # 尝试天天基金API
            url = f"{TIANTIAN_API_BASE}/js/{fund_code}.js"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                # 解析返回数据
                data = self._parse_tiantian_info(response.text, fund_code)
                if data:
                    self._save_cache(cache_key, data)
                    return data
        except Exception as e:
            print(f"天天基金API获取失败: {e}")
        
        try:
            # 尝试东方财富API
            url = f"{EASTMONEY_API_BASE}/f10/F10DataApi.aspx"
            params = {
                'type': 'jjcc',
                'code': fund_code
            }
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = self._parse_eastmoney_info(response.text, fund_code)
                if data:
                    self._save_cache(cache_key, data)
                    return data
        except Exception as e:
            print(f"东方财富API获取失败: {e}")
        
        return None
    
    def fetch_fund_history(self, fund_code, days=365):
        """获取基金历史净值数据"""
        cache_key = self._get_cache_key(fund_code, f'history_{days}')
        cached = self._load_cache(cache_key)
        if cached:
            return cached
        
        # 如果API获取失败，直接返回模拟数据用于演示
        # 实际使用时需要根据真实API格式进行解析
        try:
            # 使用东方财富API获取历史数据
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            url = f"{EASTMONEY_API_BASE}/f10/F10DataApi.aspx"
            params = {
                'type': 'lsjz',
                'code': fund_code,
                'page': 1,
                'per': days,
                'sdate': start_date,
                'edate': end_date
            }
            
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = self._parse_history_data(response.text)
                if data and len(data) > 0:
                    self._save_cache(cache_key, data)
                    return data
        except Exception as e:
            print(f"获取历史数据失败: {e}")
        
        # 如果API失败，返回模拟数据用于测试
        print(f"使用模拟数据（基金代码：{fund_code}）")
        mock_data = self._generate_mock_data(days)
        self._save_cache(cache_key, mock_data)
        return mock_data
    
    def _parse_tiantian_info(self, text, fund_code):
        """解析天天基金返回的基金信息"""
        try:
            # 实际解析逻辑需要根据API返回格式调整
            # 这里提供一个基础框架
            return {
                'code': fund_code,
                'name': '',
                'type': '',
                'net_value': 0.0,
                'update_time': datetime.now().strftime('%Y-%m-%d')
            }
        except:
            return None
    
    def _parse_eastmoney_info(self, text, fund_code):
        """解析东方财富返回的基金信息"""
        try:
            # 实际解析逻辑需要根据API返回格式调整
            return {
                'code': fund_code,
                'name': '',
                'type': '',
                'net_value': 0.0,
                'update_time': datetime.now().strftime('%Y-%m-%d')
            }
        except:
            return None
    
    def _parse_history_data(self, text):
        """解析历史数据"""
        try:
            # 尝试解析JSON格式
            if text.startswith('{') or text.startswith('['):
                import json
                data = json.loads(text)
                # 根据实际API返回格式解析
                return self._format_history_data(data)
            
            # 尝试解析HTML表格格式
            if '<table' in text:
                df = pd.read_html(text)[0]
                return self._format_dataframe(df)
            
            return None
        except Exception as e:
            print(f"解析历史数据失败: {e}")
            return None
    
    def _format_history_data(self, data):
        """格式化历史数据"""
        # 根据实际API返回格式进行格式化
        # 返回格式：[{'date': '2024-01-01', 'net_value': 1.2345, 'change': 0.01}, ...]
        result = []
        if isinstance(data, dict):
            # 处理字典格式
            pass
        elif isinstance(data, list):
            # 处理列表格式
            for item in data:
                if isinstance(item, dict):
                    result.append({
                        'date': item.get('date', ''),
                        'net_value': float(item.get('net_value', 0)),
                        'change': float(item.get('change', 0))
                    })
        return result
    
    def _format_dataframe(self, df):
        """将DataFrame格式化为标准格式"""
        result = []
        try:
            for _, row in df.iterrows():
                result.append({
                    'date': str(row.get('日期', '')),
                    'net_value': float(row.get('净值', 0)),
                    'change': float(row.get('涨跌幅', 0))
                })
        except:
            pass
        return result
    
    def get_fund_data(self, fund_code, days=365):
        """获取完整的基金数据（信息+历史）"""
        info = self.fetch_fund_info(fund_code)
        history = self.fetch_fund_history(fund_code, days)
        
        # 确保有历史数据
        if not history:
            history = self._generate_mock_data(days)
        
        # 确保有基本信息
        if not info:
            info = {
                'code': fund_code,
                'name': f'基金{fund_code}',
                'type': '未知',
                'net_value': history[-1]['net_value'] if history else 1.0,
                'update_time': datetime.now().strftime('%Y-%m-%d')
            }
        
        return {
            'info': info,
            'history': history
        }
    
    def _generate_mock_data(self, days):
        """生成模拟数据用于测试"""
        import random
        result = []
        base_value = 1.0
        current_date = datetime.now()
        
        for i in range(days, 0, -1):
            date = current_date - timedelta(days=i)
            # 模拟净值波动
            change = random.uniform(-0.02, 0.02)
            base_value = base_value * (1 + change)
            result.append({
                'date': date.strftime('%Y-%m-%d'),
                'net_value': round(base_value, 4),
                'change': round(change * 100, 2)
            })
        
        return result

