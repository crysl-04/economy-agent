# -*- coding: utf-8 -*-
"""
趋势分析模块
实现趋势判断、支撑阻力位识别
"""
import pandas as pd
import numpy as np
from indicators import TechnicalIndicators


class TrendAnalyzer:
    """趋势分析器"""
    
    def __init__(self, indicators):
        """
        初始化
        :param indicators: TechnicalIndicators实例
        """
        self.indicators = indicators
        self.df = indicators.df
    
    def analyze_trend(self):
        """
        分析趋势
        :return: dict，包含短期、中期、长期趋势
        """
        if self.df.empty or len(self.df) < 60:
            return {
                'short_term': 'unknown',
                'medium_term': 'unknown',
                'long_term': 'unknown',
                'trend_strength': 0
            }
        
        # 计算各周期MA
        ma_result = self.indicators.calculate_ma()
        
        # 短期趋势（MA5和MA10）
        short_trend = self._get_ma_trend(ma_result, ['MA5', 'MA10'])
        
        # 中期趋势（MA10和MA20）
        medium_trend = self._get_ma_trend(ma_result, ['MA10', 'MA20'])
        
        # 长期趋势（MA20和MA60）
        long_trend = self._get_ma_trend(ma_result, ['MA20', 'MA60'])
        
        # 计算趋势强度
        trend_strength = self._calculate_trend_strength(short_trend, medium_trend, long_trend)
        
        return {
            'short_term': short_trend,
            'medium_term': medium_trend,
            'long_term': long_trend,
            'trend_strength': trend_strength
        }
    
    def _get_ma_trend(self, ma_result, ma_keys):
        """
        根据MA判断趋势
        :param ma_result: MA计算结果
        :param ma_keys: MA键列表，如['MA5', 'MA10']
        :return: 'up', 'down', 'sideways'
        """
        if len(ma_keys) < 2:
            return 'unknown'
        
        ma1_key = ma_keys[0]
        ma2_key = ma_keys[1]
        
        if ma1_key not in ma_result or ma2_key not in ma_result:
            return 'unknown'
        
        ma1_values = ma_result[ma1_key]
        ma2_values = ma_result[ma2_key]
        
        if not ma1_values or not ma2_values:
            return 'unknown'
        
        # 获取最近的有效值
        ma1_recent = [v for v in ma1_values if pd.notna(v)]
        ma2_recent = [v for v in ma2_values if pd.notna(v)]
        
        if len(ma1_recent) < 2 or len(ma2_recent) < 2:
            return 'unknown'
        
        # 比较最近两个值的变化
        ma1_diff = ma1_recent[-1] - ma1_recent[-2]
        ma2_diff = ma2_recent[-1] - ma2_recent[-2]
        
        # 判断趋势
        if ma1_recent[-1] > ma2_recent[-1] and ma1_diff > 0:
            return 'up'
        elif ma1_recent[-1] < ma2_recent[-1] and ma1_diff < 0:
            return 'down'
        else:
            return 'sideways'
    
    def _calculate_trend_strength(self, short, medium, long):
        """
        计算趋势强度（0-100）
        :param short: 短期趋势
        :param medium: 中期趋势
        :param long: 长期趋势
        :return: 趋势强度分数
        """
        score = 0
        
        # 如果三个趋势一致，强度高
        if short == medium == long:
            if short == 'up':
                score = 80
            elif short == 'down':
                score = 80
            else:
                score = 30
        
        # 如果两个趋势一致
        elif (short == medium) or (medium == long) or (short == long):
            if 'up' in [short, medium, long]:
                score = 60
            elif 'down' in [short, medium, long]:
                score = 60
            else:
                score = 40
        
        # 趋势不一致，强度低
        else:
            score = 20
        
        return score
    
    def find_support_resistance(self, window=20):
        """
        识别支撑位和阻力位
        :param window: 窗口大小
        :return: dict，包含支撑位和阻力位
        """
        if self.df.empty or len(self.df) < window:
            return {
                'support': None,
                'resistance': None,
                'support_levels': [],
                'resistance_levels': []
            }
        
        prices = self.df['net_value'].values
        
        # 使用滚动窗口找局部最高点和最低点
        support_levels = []
        resistance_levels = []
        
        for i in range(window, len(prices) - window):
            # 检查是否为局部最低点（支撑位）
            if prices[i] == min(prices[i-window:i+window+1]):
                support_levels.append({
                    'price': float(prices[i]),
                    'index': i,
                    'date': str(self.df.iloc[i]['date'])
                })
            
            # 检查是否为局部最高点（阻力位）
            if prices[i] == max(prices[i-window:i+window+1]):
                resistance_levels.append({
                    'price': float(prices[i]),
                    'index': i,
                    'date': str(self.df.iloc[i]['date'])
                })
        
        # 获取最近的支撑位和阻力位
        current_price = float(prices[-1])
        
        # 最近的支撑位（低于当前价格）
        recent_support = [s for s in support_levels if s['price'] < current_price]
        support = recent_support[-1]['price'] if recent_support else None
        
        # 最近的阻力位（高于当前价格）
        recent_resistance = [r for r in resistance_levels if r['price'] > current_price]
        resistance = recent_resistance[0]['price'] if recent_resistance else None
        
        # 如果找不到，使用最近N天的最值
        if support is None:
            recent_low = float(prices[-window:].min()) if len(prices) >= window else float(prices.min())
            support = recent_low
        
        if resistance is None:
            recent_high = float(prices[-window:].max()) if len(prices) >= window else float(prices.max())
            resistance = recent_high
        
        return {
            'support': support,
            'resistance': resistance,
            'support_levels': support_levels[-5:],  # 最近5个支撑位
            'resistance_levels': resistance_levels[-5:]  # 最近5个阻力位
        }
    
    def get_price_position(self):
        """
        获取当前价格在支撑阻力区间的位置
        :return: 0-1之间的值，0表示接近支撑位，1表示接近阻力位
        """
        if self.df.empty:
            return 0.5
        
        current_price = float(self.df['net_value'].iloc[-1])
        sr = self.find_support_resistance()
        
        support = sr['support']
        resistance = sr['resistance']
        
        if support is None or resistance is None:
            return 0.5
        
        if resistance == support:
            return 0.5
        
        # 计算位置（0-1之间）
        position = (current_price - support) / (resistance - support)
        return max(0, min(1, position))  # 限制在0-1之间
    
    def get_trend_summary(self):
        """获取趋势分析摘要"""
        trend = self.analyze_trend()
        sr = self.find_support_resistance()
        position = self.get_price_position()
        
        return {
            'trend': trend,
            'support_resistance': sr,
            'price_position': position,
            'current_price': float(self.df['net_value'].iloc[-1]) if not self.df.empty else None
        }

