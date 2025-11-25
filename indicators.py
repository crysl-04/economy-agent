# -*- coding: utf-8 -*-
"""
技术指标计算模块
实现MA、RSI、MACD、布林带等指标
"""
import pandas as pd
import numpy as np
from config import (
    MA_PERIODS, RSI_PERIOD, MACD_FAST, 
    MACD_SLOW, MACD_SIGNAL, BOLL_PERIOD, BOLL_STD
)


class TechnicalIndicators:
    """技术指标计算类"""
    
    def __init__(self, data):
        """
        初始化
        :param data: 基金历史数据列表，格式：[{'date': '2024-01-01', 'net_value': 1.2345, 'change': 0.01}, ...]
        """
        self.data = data
        self.df = self._prepare_dataframe()
    
    def _prepare_dataframe(self):
        """准备DataFrame数据"""
        if not self.data:
            return pd.DataFrame()
        
        df = pd.DataFrame(self.data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        df = df.reset_index(drop=True)
        df['net_value'] = pd.to_numeric(df['net_value'], errors='coerce')
        return df
    
    def calculate_ma(self, periods=None):
        """
        计算移动平均线
        :param periods: 周期列表，默认使用配置中的周期
        :return: dict，包含各周期的MA值
        """
        if periods is None:
            periods = MA_PERIODS
        
        if self.df.empty or 'net_value' not in self.df.columns:
            return {}
        
        result = {}
        for period in periods:
            if len(self.df) >= period:
                ma_values = self.df['net_value'].rolling(window=period).mean()
                result[f'MA{period}'] = ma_values.tolist()
            else:
                result[f'MA{period}'] = []
        
        return result
    
    def calculate_rsi(self, period=None):
        """
        计算相对强弱指标RSI
        :param period: RSI周期，默认使用配置中的周期
        :return: RSI值列表
        """
        if period is None:
            period = RSI_PERIOD
        
        if self.df.empty or 'net_value' not in self.df.columns:
            return []
        
        if len(self.df) < period + 1:
            return []
        
        # 计算价格变化
        delta = self.df['net_value'].diff()
        
        # 分离上涨和下跌
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        # 计算平均收益和平均损失
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        # 计算RS和RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.fillna(50).tolist()  # 填充NaN为50（中性值）
    
    def calculate_macd(self, fast=None, slow=None, signal=None):
        """
        计算MACD指标
        :param fast: 快线周期
        :param slow: 慢线周期
        :param signal: 信号线周期
        :return: dict，包含DIF、DEA、MACD柱
        """
        if fast is None:
            fast = MACD_FAST
        if slow is None:
            slow = MACD_SLOW
        if signal is None:
            signal = MACD_SIGNAL
        
        if self.df.empty or 'net_value' not in self.df.columns:
            return {'DIF': [], 'DEA': [], 'MACD': []}
        
        if len(self.df) < slow:
            return {'DIF': [], 'DEA': [], 'MACD': []}
        
        # 计算EMA
        ema_fast = self.df['net_value'].ewm(span=fast, adjust=False).mean()
        ema_slow = self.df['net_value'].ewm(span=slow, adjust=False).mean()
        
        # 计算DIF（快线-慢线）
        dif = ema_fast - ema_slow
        
        # 计算DEA（DIF的EMA）
        dea = dif.ewm(span=signal, adjust=False).mean()
        
        # 计算MACD柱（DIF-DEA的2倍）
        macd = (dif - dea) * 2
        
        return {
            'DIF': dif.tolist(),
            'DEA': dea.tolist(),
            'MACD': macd.tolist()
        }
    
    def calculate_bollinger_bands(self, period=None, std_dev=None):
        """
        计算布林带
        :param period: 周期
        :param std_dev: 标准差倍数
        :return: dict，包含上轨、中轨、下轨
        """
        if period is None:
            period = BOLL_PERIOD
        if std_dev is None:
            std_dev = BOLL_STD
        
        if self.df.empty or 'net_value' not in self.df.columns:
            return {'upper': [], 'middle': [], 'lower': []}
        
        if len(self.df) < period:
            return {'upper': [], 'middle': [], 'lower': []}
        
        # 中轨（移动平均线）
        middle = self.df['net_value'].rolling(window=period).mean()
        
        # 标准差
        std = self.df['net_value'].rolling(window=period).std()
        
        # 上轨和下轨
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        
        return {
            'upper': upper.tolist(),
            'middle': middle.tolist(),
            'lower': lower.tolist()
        }
    
    def get_latest_values(self):
        """获取最新的指标值"""
        result = {}
        
        # MA
        ma_result = self.calculate_ma()
        for key, values in ma_result.items():
            if values:
                result[key] = values[-1]
        
        # RSI
        rsi_values = self.calculate_rsi()
        if rsi_values:
            result['RSI'] = rsi_values[-1]
        
        # MACD
        macd_result = self.calculate_macd()
        if macd_result['DIF']:
            result['MACD_DIF'] = macd_result['DIF'][-1]
            result['MACD_DEA'] = macd_result['DEA'][-1]
            result['MACD'] = macd_result['MACD'][-1]
        
        # 布林带
        boll_result = self.calculate_bollinger_bands()
        if boll_result['upper']:
            result['BOLL_upper'] = boll_result['upper'][-1]
            result['BOLL_middle'] = boll_result['middle'][-1]
            result['BOLL_lower'] = boll_result['lower'][-1]
        
        # 当前净值
        if not self.df.empty:
            result['current_price'] = self.df['net_value'].iloc[-1]
        
        return result
    
    def get_all_indicators(self):
        """获取所有指标数据"""
        return {
            'MA': self.calculate_ma(),
            'RSI': self.calculate_rsi(),
            'MACD': self.calculate_macd(),
            'BOLL': self.calculate_bollinger_bands(),
            'prices': self.df['net_value'].tolist() if not self.df.empty else [],
            'dates': self.df['date'].dt.strftime('%Y-%m-%d').tolist() if not self.df.empty else []
        }

