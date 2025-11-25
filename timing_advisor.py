# -*- coding: utf-8 -*-
"""
买入卖出时机建议模块
综合技术指标、趋势分析，生成买入/卖出建议
"""
from indicators import TechnicalIndicators
from trend_analyzer import TrendAnalyzer
from risk_assessor import RiskAssessor
from config import RSI_OVERSOLD, RSI_OVERBOUGHT


class TimingAdvisor:
    """买入卖出时机建议器"""
    
    def __init__(self, fund_data):
        """
        初始化
        :param fund_data: 基金数据，格式：{'info': {...}, 'history': [...]}
        """
        self.fund_data = fund_data
        self.history = fund_data.get('history', [])
        
        # 初始化各个分析模块
        self.indicators = TechnicalIndicators(self.history)
        self.trend_analyzer = TrendAnalyzer(self.indicators)
        self.risk_assessor = RiskAssessor(self.indicators)
    
    def analyze(self):
        """
        综合分析并生成建议
        :return: dict，包含建议和分析结果
        """
        # 获取技术指标
        latest_values = self.indicators.get_latest_values()
        
        # 获取趋势分析
        trend_summary = self.trend_analyzer.get_trend_summary()
        
        # 获取风险评估
        risk_summary = self.risk_assessor.get_risk_summary()
        
        # 计算买入卖出信号
        signals = self._calculate_signals(latest_values, trend_summary)
        
        # 生成建议
        advice = self._generate_advice(signals, trend_summary)
        
        # 综合评分
        score = self._calculate_score(signals, trend_summary)
        
        return {
            'advice': advice,
            'score': score,
            'signals': signals,
            'indicators': latest_values,
            'trend': trend_summary,
            'risk': risk_summary,
            'details': self._get_analysis_details(latest_values, trend_summary, signals)
        }
    
    def _calculate_signals(self, indicators, trend_summary):
        """
        计算买入卖出信号
        :param indicators: 技术指标值
        :param trend_summary: 趋势分析摘要
        :return: dict，包含各种信号
        """
        signals = {
            'buy_signals': [],
            'sell_signals': [],
            'buy_score': 0,
            'sell_score': 0
        }
        
        # RSI信号
        rsi = indicators.get('RSI')
        if rsi:
            if rsi < RSI_OVERSOLD:
                signals['buy_signals'].append({
                    'type': 'RSI',
                    'message': f'RSI指标显示超卖（{rsi:.2f}），可能存在买入机会',
                    'strength': 'strong' if rsi < 25 else 'moderate'
                })
                signals['buy_score'] += 20 if rsi < 25 else 10
            elif rsi > RSI_OVERBOUGHT:
                signals['sell_signals'].append({
                    'type': 'RSI',
                    'message': f'RSI指标显示超买（{rsi:.2f}），可能存在卖出机会',
                    'strength': 'strong' if rsi > 75 else 'moderate'
                })
                signals['sell_score'] += 20 if rsi > 75 else 10
        
        # MACD信号
        macd_dif = indicators.get('MACD_DIF')
        macd_dea = indicators.get('MACD_DEA')
        if macd_dif and macd_dea:
            # MACD金叉
            if macd_dif > macd_dea:
                signals['buy_signals'].append({
                    'type': 'MACD',
                    'message': 'MACD出现金叉，趋势可能转强',
                    'strength': 'moderate'
                })
                signals['buy_score'] += 15
            # MACD死叉
            elif macd_dif < macd_dea:
                signals['sell_signals'].append({
                    'type': 'MACD',
                    'message': 'MACD出现死叉，趋势可能转弱',
                    'strength': 'moderate'
                })
                signals['sell_score'] += 15
        
        # 移动平均线信号
        current_price = indicators.get('current_price')
        ma5 = indicators.get('MA5')
        ma10 = indicators.get('MA10')
        ma20 = indicators.get('MA20')
        
        if current_price and ma5 and ma10:
            # 价格突破MA5和MA10
            if current_price > ma5 and current_price > ma10:
                signals['buy_signals'].append({
                    'type': 'MA',
                    'message': '价格突破短期均线，短期趋势向上',
                    'strength': 'moderate'
                })
                signals['buy_score'] += 10
            elif current_price < ma5 and current_price < ma10:
                signals['sell_signals'].append({
                    'type': 'MA',
                    'message': '价格跌破短期均线，短期趋势向下',
                    'strength': 'moderate'
                })
                signals['sell_score'] += 10
        
        if current_price and ma20:
            # 价格突破MA20
            if current_price > ma20:
                signals['buy_signals'].append({
                    'type': 'MA',
                    'message': '价格突破中期均线，中期趋势向上',
                    'strength': 'strong'
                })
                signals['buy_score'] += 15
            elif current_price < ma20:
                signals['sell_signals'].append({
                    'type': 'MA',
                    'message': '价格跌破中期均线，中期趋势向下',
                    'strength': 'strong'
                })
                signals['sell_score'] += 15
        
        # 趋势信号
        trend = trend_summary.get('trend', {})
        trend_strength = trend.get('trend_strength', 0)
        
        if trend.get('short_term') == 'up' and trend.get('medium_term') == 'up':
            signals['buy_signals'].append({
                'type': 'TREND',
                'message': '短期和中期趋势均向上',
                'strength': 'strong' if trend_strength > 60 else 'moderate'
            })
            signals['buy_score'] += 15 if trend_strength > 60 else 10
        elif trend.get('short_term') == 'down' and trend.get('medium_term') == 'down':
            signals['sell_signals'].append({
                'type': 'TREND',
                'message': '短期和中期趋势均向下',
                'strength': 'strong' if trend_strength > 60 else 'moderate'
            })
            signals['sell_score'] += 15 if trend_strength > 60 else 10
        
        # 支撑阻力位信号
        sr = trend_summary.get('support_resistance', {})
        support = sr.get('support')
        resistance = sr.get('resistance')
        position = trend_summary.get('price_position', 0.5)
        
        if current_price and support:
            # 接近支撑位
            if (current_price - support) / support < 0.02:  # 距离支撑位2%以内
                signals['buy_signals'].append({
                    'type': 'SUPPORT',
                    'message': f'价格接近支撑位（{support:.4f}），可能存在买入机会',
                    'strength': 'moderate'
                })
                signals['buy_score'] += 10
        
        if current_price and resistance:
            # 接近阻力位
            if (resistance - current_price) / current_price < 0.02:  # 距离阻力位2%以内
                signals['sell_signals'].append({
                    'type': 'RESISTANCE',
                    'message': f'价格接近阻力位（{resistance:.4f}），可能存在卖出机会',
                    'strength': 'moderate'
                })
                signals['sell_score'] += 10
        
        return signals
    
    def _generate_advice(self, signals, trend_summary):
        """
        生成建议
        :param signals: 信号
        :param trend_summary: 趋势分析摘要
        :return: dict，包含建议类型和说明
        """
        buy_score = signals['buy_score']
        sell_score = signals['sell_score']
        
        # 计算净得分
        net_score = buy_score - sell_score
        
        if net_score >= 30:
            advice_type = 'strong_buy'
            advice_text = '强烈建议买入'
            advice_detail = '多个技术指标显示买入信号，建议考虑买入'
        elif net_score >= 15:
            advice_type = 'buy'
            advice_text = '建议买入'
            advice_detail = '部分技术指标显示买入信号，可以适当买入'
        elif net_score <= -30:
            advice_type = 'strong_sell'
            advice_text = '强烈建议卖出'
            advice_detail = '多个技术指标显示卖出信号，建议考虑卖出'
        elif net_score <= -15:
            advice_type = 'sell'
            advice_text = '建议卖出'
            advice_detail = '部分技术指标显示卖出信号，可以适当卖出'
        else:
            advice_type = 'hold'
            advice_text = '建议观望'
            advice_detail = '技术指标信号不明确，建议继续观望'
        
        return {
            'type': advice_type,
            'text': advice_text,
            'detail': advice_detail,
            'buy_score': buy_score,
            'sell_score': sell_score,
            'net_score': net_score
        }
    
    def _calculate_score(self, signals, trend_summary):
        """
        计算综合评分（0-100）
        :param signals: 信号
        :param trend_summary: 趋势分析摘要
        :return: 综合评分
        """
        buy_score = signals['buy_score']
        sell_score = signals['sell_score']
        
        # 基础分数50（中性）
        base_score = 50
        
        # 根据买入卖出信号调整
        net_score = buy_score - sell_score
        
        # 转换为0-100的分数
        final_score = base_score + (net_score * 0.5)
        
        # 限制在0-100之间
        final_score = max(0, min(100, final_score))
        
        return round(final_score, 2)
    
    def _get_analysis_details(self, indicators, trend_summary, signals):
        """
        获取分析详情
        :param indicators: 技术指标
        :param trend_summary: 趋势分析摘要
        :param signals: 信号
        :return: 分析详情文本
        """
        details = []
        
        # 当前价格
        current_price = indicators.get('current_price')
        if current_price:
            details.append(f"当前净值：{current_price:.4f}")
        
        # 趋势信息
        trend = trend_summary.get('trend', {})
        if trend:
            short_term = trend.get('short_term', 'unknown')
            medium_term = trend.get('medium_term', 'unknown')
            details.append(f"短期趋势：{self._translate_trend(short_term)}")
            details.append(f"中期趋势：{self._translate_trend(medium_term)}")
        
        # 支撑阻力位
        sr = trend_summary.get('support_resistance', {})
        if sr.get('support'):
            details.append(f"支撑位：{sr['support']:.4f}")
        if sr.get('resistance'):
            details.append(f"阻力位：{sr['resistance']:.4f}")
        
        # 买入信号
        if signals['buy_signals']:
            details.append(f"\n买入信号（{len(signals['buy_signals'])}个）：")
            for signal in signals['buy_signals']:
                details.append(f"  - {signal['message']}")
        
        # 卖出信号
        if signals['sell_signals']:
            details.append(f"\n卖出信号（{len(signals['sell_signals'])}个）：")
            for signal in signals['sell_signals']:
                details.append(f"  - {signal['message']}")
        
        return '\n'.join(details)
    
    def _translate_trend(self, trend):
        """翻译趋势"""
        trend_map = {
            'up': '上升',
            'down': '下降',
            'sideways': '震荡',
            'unknown': '未知'
        }
        return trend_map.get(trend, '未知')

