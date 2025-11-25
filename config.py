# -*- coding: utf-8 -*-
"""
配置文件
"""
import os

# Flask配置
SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
DEBUG = True
PORT = int(os.environ.get('PORT', 5001))  # 默认端口5001，可通过环境变量PORT修改
HOST = os.environ.get('HOST', '0.0.0.0')  # 默认监听所有地址

# 数据源配置
TIANTIAN_API_BASE = 'http://fund.eastmoney.com'
EASTMONEY_API_BASE = 'http://api.fund.eastmoney.com'

# 数据缓存配置（秒）
CACHE_EXPIRE_TIME = 300  # 5分钟

# 技术指标参数
MA_PERIODS = [5, 10, 20, 60]  # 移动平均线周期
RSI_PERIOD = 14  # RSI周期
MACD_FAST = 12  # MACD快线
MACD_SLOW = 26  # MACD慢线
MACD_SIGNAL = 9  # MACD信号线
BOLL_PERIOD = 20  # 布林带周期
BOLL_STD = 2  # 布林带标准差倍数

# 买入卖出信号阈值
RSI_OVERSOLD = 30  # RSI超卖阈值
RSI_OVERBOUGHT = 70  # RSI超买阈值

# 数据存储路径
DATA_DIR = 'data'
CACHE_DIR = 'cache'

