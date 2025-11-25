# -*- coding: utf-8 -*-
"""
风险评估模块
计算波动率、最大回撤、风险等级
"""
import pandas as pd
import numpy as np
from indicators import TechnicalIndicators


class RiskAssessor:
    """风险评估器"""
    
    def __init__(self, indicators):
        """
        初始化
        :param indicators: TechnicalIndicators实例
        """
        self.indicators = indicators
        self.df = indicators.df
    
    def calculate_volatility(self, period=30):
        """
        计算波动率
        :param period: 计算周期（天数）
        :return: 波动率（年化）
        """
        if self.df.empty or len(self.df) < period:
            return 0.0
        
        # 计算收益率
        returns = self.df['net_value'].pct_change().dropna()
        
        if len(returns) < period:
            period = len(returns)
        
        # 取最近period天的收益率
        recent_returns = returns.tail(period)
        
        # 计算标准差（日波动率）
        daily_volatility = recent_returns.std()
        
        # 年化波动率（假设一年252个交易日）
        annual_volatility = daily_volatility * np.sqrt(252)
        
        return float(annual_volatility * 100)  # 转换为百分比
    
    def calculate_max_drawdown(self):
        """
        计算最大回撤
        :return: dict，包含最大回撤值和相关信息
        """
        if self.df.empty or len(self.df) < 2:
            return {
                'max_drawdown': 0.0,
                'max_drawdown_pct': 0.0,
                'peak_date': None,
                'trough_date': None
            }
        
        prices = self.df['net_value'].values
        dates = self.df['date'].values
        
        # 计算累计最高价
        cumulative_max = np.maximum.accumulate(prices)
        
        # 计算回撤
        drawdown = (prices - cumulative_max) / cumulative_max
        
        # 最大回撤
        max_dd = float(drawdown.min())
        max_dd_pct = abs(max_dd) * 100
        
        # 找到最大回撤的位置
        max_dd_idx = int(np.argmin(drawdown))
        
        # 找到峰值位置（最大回撤之前的最高点）
        peak_idx = 0
        for i in range(max_dd_idx, -1, -1):
            if prices[i] == cumulative_max[max_dd_idx]:
                peak_idx = i
                break
        
        return {
            'max_drawdown': max_dd,
            'max_drawdown_pct': max_dd_pct,
            'peak_date': str(dates[peak_idx]) if peak_idx < len(dates) else None,
            'trough_date': str(dates[max_dd_idx]) if max_dd_idx < len(dates) else None
        }
    
    def calculate_sharpe_ratio(self, risk_free_rate=0.03):
        """
        计算夏普比率
        :param risk_free_rate: 无风险利率（年化）
        :return: 夏普比率
        """
        if self.df.empty or len(self.df) < 30:
            return 0.0
        
        # 计算收益率
        returns = self.df['net_value'].pct_change().dropna()
        
        if len(returns) < 30:
            return 0.0
        
        # 年化收益率
        annual_return = returns.mean() * 252
        
        # 年化波动率
        annual_volatility = returns.std() * np.sqrt(252)
        
        if annual_volatility == 0:
            return 0.0
        
        # 夏普比率
        sharpe = (annual_return - risk_free_rate) / annual_volatility
        
        return float(sharpe)
    
    def assess_risk_level(self):
        """
        评估风险等级
        :return: 'low', 'medium', 'high'
        """
        volatility = self.calculate_volatility()
        max_dd = self.calculate_max_drawdown()
        
        # 根据波动率和最大回撤判断风险等级
        if volatility < 15 and max_dd['max_drawdown_pct'] < 10:
            return 'low'
        elif volatility < 30 and max_dd['max_drawdown_pct'] < 20:
            return 'medium'
        else:
            return 'high'
    
    def get_risk_summary(self):
        """获取风险评估摘要"""
        volatility = self.calculate_volatility()
        max_dd = self.calculate_max_drawdown()
        sharpe = self.calculate_sharpe_ratio()
        risk_level = self.assess_risk_level()
        
        return {
            'volatility': volatility,
            'max_drawdown': max_dd,
            'sharpe_ratio': sharpe,
            'risk_level': risk_level
        }

