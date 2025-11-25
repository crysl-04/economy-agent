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
        print(f"[数据获取] 开始获取基金{fund_code}的历史数据...")
        cache_key = self._get_cache_key(fund_code, f'history_{days}')
        cached = self._load_cache(cache_key)
        if cached:
            # 处理缓存数据格式（可能是字典或列表）
            if isinstance(cached, dict) and 'history' in cached:
                print(f"[数据获取] 从缓存加载数据，共{len(cached['history'])}条")
            elif isinstance(cached, list):
                print(f"[数据获取] 从缓存加载数据，共{len(cached)}条")
            return cached
        print(f"[数据获取] 缓存未命中，开始请求API...")
        
        # 使用东方财富基金历史净值API
        # 完全按照test_api_direct.py的逻辑
        try:
            # 设置日期范围（与测试工具完全一致）
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            
            # API地址和参数（与测试工具完全一致）
            url = "http://api.fund.eastmoney.com/f10/lsjz"
            params = {
                'callback': 'jQuery',
                'fundCode': fund_code,
                'pageIndex': 1,
                'pageSize': 100,  # 与测试工具一致
                'startDate': start_date,
                'endDate': end_date,
                '_': int(datetime.now().timestamp() * 1000)  # 与测试工具一致，使用datetime.now()
            }
            headers = {
                'Referer': f'http://fund.eastmoney.com/{fund_code}.html',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            print(f"[API请求] 基金代码: {fund_code}, 日期范围: {start_date} 至 {end_date}")
            print(f"[API请求] 参数: {params}")
            print(f"[API请求] 发送请求到: {url}")
            response = self.session.get(url, params=params, headers=headers, timeout=15)
            print(f"[API请求] HTTP状态码: {response.status_code}")
            
            if response.status_code == 200:
                response_text = response.text
                print(f"[API请求] 响应长度: {len(response_text)} 字符")
                
                # 如果响应太短，可能是错误信息或空数据
                if len(response_text) < 200:
                    print(f"[API请求] ⚠️ 响应内容异常（太短），完整响应:")
                    try:
                        print(f"  {response_text}")
                    except:
                        print(f"  {response_text.encode('utf-8', errors='ignore').decode('utf-8', errors='ignore')}")
                    
                    # 检查是否是空数据响应
                    if 'TotalCount":0' in response_text or '"Data":null' in response_text:
                        print(f"[API请求] ⚠️ API返回TotalCount=0，该日期范围内没有数据")
                        print(f"[API请求] 可能原因：1) 基金是新基金，历史数据不足 2) 基金代码不存在")
                        print(f"[API请求] 建议：访问 http://fund.eastmoney.com/{fund_code}.html 确认基金是否存在")
                        return None
                    elif 'error' in response_text.lower() or 'Error' in response_text:
                        print(f"[API请求] ✗ API返回了错误信息")
                        return None
                else:
                    print(f"[API请求] 响应前500字符: {response_text[:500]}")
                
                data = self._parse_eastmoney_history(response_text, fund_code)
                if data and isinstance(data, dict) and 'history' in data and len(data['history']) > 0:
                    self._save_cache(cache_key, data)
                    print(f"[数据获取] ✓ 成功获取基金{fund_code}的历史数据，共{len(data['history'])}条")
                    return data
                elif data and isinstance(data, list) and len(data) > 0:
                    # 兼容旧格式（列表）
                    self._save_cache(cache_key, data)
                    print(f"[数据获取] ✓ 成功获取基金{fund_code}的历史数据，共{len(data)}条")
                    return data
                else:
                    print(f"[数据获取] ✗ 基金{fund_code}的API返回数据为空或解析失败")
        except Exception as e:
            print(f"[数据获取] ✗ 获取历史数据失败: {e}")
            import traceback
            traceback.print_exc()
        
        # API失败时，不返回模拟数据，而是返回None，让调用者知道获取失败
        print(f"[数据获取] ✗ 警告：无法获取基金{fund_code}的真实数据")
        return None
    
    def _parse_tiantian_info(self, text, fund_code):
        """解析天天基金返回的基金信息"""
        try:
            # 使用东方财富基金API获取基本信息
            api_url = f"http://api.fund.eastmoney.com/f10/lsjz"
            params = {
                'callback': 'jQuery',
                'fundCode': fund_code,
                'pageIndex': 1,
                'pageSize': 1
            }
            headers = {
                'Referer': f'http://fund.eastmoney.com/{fund_code}.html'
            }
            
            response = self.session.get(api_url, params=params, headers=headers, timeout=10)
            if response.status_code == 200:
                # 尝试解析JSONP格式
                text = response.text
                if 'jQuery' in text:
                    # 提取JSON部分
                    import re
                    json_match = re.search(r'\{.*\}', text)
                    if json_match:
                        import json
                        data = json.loads(json_match.group())
                        if data.get('Data') and len(data['Data']) > 0:
                            fund_data = data['Data'][0]
                            return {
                                'code': fund_code,
                                'name': f'基金{fund_code}',  # API可能不包含名称
                                'type': '未知',
                                'net_value': float(fund_data.get('DWJZ', 0)),  # 单位净值
                                'update_time': fund_data.get('FSRQ', datetime.now().strftime('%Y-%m-%d'))
                            }
            
            # 如果API失败，尝试使用网页解析（需要beautifulsoup4）
            try:
                try:
                    from bs4 import BeautifulSoup
                    url = f"http://fund.eastmoney.com/{fund_code}.html"
                    response = self.session.get(url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, 'html.parser')
                        
                        # 使用多种方法提取基金名称
                        name = None
                        title = soup.find('title')
                        if title:
                            title_text = title.get_text(strip=True)
                            if '_' in title_text:
                                name = title_text.split('_')[0].strip()
                            elif '(' in title_text:
                                name = title_text.split('(')[0].strip()
                            else:
                                name = title_text.replace('东方财富网', '').replace('_', '').strip()
                        
                        if not name or name == '':
                            name_elem = soup.find('div', class_='fundDetail-tit')
                            if name_elem:
                                name = name_elem.get_text(strip=True)
                        
                        if not name or name == '':
                            name = f'基金{fund_code}'
                        
                        return {
                            'code': fund_code,
                            'name': name,
                            'type': '混合型',
                            'net_value': 0.0,
                            'update_time': datetime.now().strftime('%Y-%m-%d')
                        }
                except ImportError:
                    # 如果没有安装beautifulsoup4，跳过网页解析
                    pass
            except:
                pass
            
            # 如果都失败，返回基本信息
            return {
                'code': fund_code,
                'name': f'基金{fund_code}',
                'type': '未知',
                'net_value': 0.0,
                'update_time': datetime.now().strftime('%Y-%m-%d')
            }
        except Exception as e:
            print(f"解析基金信息失败: {e}")
            return {
                'code': fund_code,
                'name': f'基金{fund_code}',
                'type': '未知',
                'net_value': 0.0,
                'update_time': datetime.now().strftime('%Y-%m-%d')
            }
    
    def _get_fund_type_name(self, fund_type_code):
        """将基金类型代码转换为中文名称"""
        fund_type_map = {
            '001': '股票型',
            '002': '混合型',
            '003': '债券型',
            '004': '指数型',
            '005': 'QDII',
            '006': 'ETF',
            '007': 'LOF',
            '008': '货币型',
            '009': '保本型',
            '010': '分级基金',
            '011': '封闭式',
            '012': '其他'
        }
        return fund_type_map.get(str(fund_type_code), str(fund_type_code))
    
    def _parse_eastmoney_info(self, text, fund_code):
        """解析东方财富返回的基金信息"""
        try:
            # 使用东方财富基金详情页API
            url = f"http://fund.eastmoney.com/{fund_code}.html"
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                from bs4 import BeautifulSoup
                try:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # 方法1: 从title标签提取基金名称
                    name = None
                    title = soup.find('title')
                    if title:
                        title_text = title.get_text(strip=True)
                        # title格式通常是: "基金名称_基金代码_基金类型_东方财富网"
                        if '_' in title_text:
                            name = title_text.split('_')[0].strip()
                        elif '(' in title_text:
                            name = title_text.split('(')[0].strip()
                        else:
                            name = title_text.replace('东方财富网', '').replace('_', '').strip()
                    
                    # 方法2: 从fundDetail-tit类提取
                    if not name or name == '':
                        name_elem = soup.find('div', class_='fundDetail-tit')
                        if name_elem:
                            name = name_elem.get_text(strip=True)
                    
                    # 方法3: 从h1标签提取
                    if not name or name == '':
                        h1_elem = soup.find('h1')
                        if h1_elem:
                            name = h1_elem.get_text(strip=True)
                    
                    # 方法4: 从data-name属性提取
                    if not name or name == '':
                        name_elem = soup.find(attrs={'data-name': True})
                        if name_elem:
                            name = name_elem.get('data-name', '').strip()
                    
                    # 如果还是获取不到，使用默认值
                    if not name or name == '':
                        name = f'基金{fund_code}'
                        print(f"[基金信息] 无法从网页提取基金名称，使用默认值: {name}")
                    else:
                        print(f"[基金信息] 成功提取基金名称: {name}")
                    
                    # 提取净值
                    net_value = 0.0
                    net_elem = soup.find('span', class_='ui-num')
                    if net_elem:
                        try:
                            net_value = float(net_elem.get_text(strip=True))
                        except:
                            pass
                    
                    return {
                        'code': fund_code,
                        'name': name,
                        'type': '混合型',  # 默认值，实际类型从历史数据API获取
                        'net_value': net_value,
                        'update_time': datetime.now().strftime('%Y-%m-%d')
                    }
                except Exception as e:
                    print(f"[基金信息] 解析网页失败: {e}")
                    import traceback
                    traceback.print_exc()
            
            return {
                'code': fund_code,
                'name': f'基金{fund_code}',
                'type': '未知',
                'net_value': 0.0,
                'update_time': datetime.now().strftime('%Y-%m-%d')
            }
        except Exception as e:
            print(f"解析东方财富信息失败: {e}")
            return {
                'code': fund_code,
                'name': f'基金{fund_code}',
                'type': '未知',
                'net_value': 0.0,
                'update_time': datetime.now().strftime('%Y-%m-%d')
            }
    
    def _parse_eastmoney_history(self, text, fund_code):
        """解析东方财富历史净值数据（JSONP格式）"""
        try:
            import json
            import re
            
            # 提取JSONP中的JSON部分
            # 格式通常是：jQuery({...}) 或 jQuery(...)({...})
            # 尝试多种匹配方式以确保兼容性
            json_match = None
            json_str = None
            
            # 方式1：匹配 jQuery({...}) 或 jQuery(...)({...})
            json_match = re.search(r'jQuery\s*\(?\s*(\{.*\})\s*\)?;?\s*$', text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # 方式2：匹配 jQuery({...}) 带括号
                json_match = re.search(r'jQuery\s*\((\{.*\})\)', text, re.DOTALL)
                if json_match:
                    json_str = json_match.group(1)
                else:
                    # 方式3：直接提取包含Data字段的大括号内容
                    json_match = re.search(r'(\{.*"Data".*\})', text, re.DOTALL)
                    if json_match:
                        json_str = json_match.group(1)
            
            if not json_str:
                print(f"[解析] ✗ 无法提取JSON部分")
                print(f"[解析] 响应长度: {len(text)} 字符")
                print(f"[解析] 完整响应内容: {text}")
                return None
            
            # 解析JSON
            try:
                data = json.loads(json_str)
                print(f"[解析] JSON解析成功，顶级键: {list(data.keys())}")
            except json.JSONDecodeError as e:
                print(f"[解析] ✗ JSON解析失败: {e}")
                print(f"[解析] 尝试解析的JSON字符串（前500字符）: {json_str[:500]}")
                return None
            
            # 检查TotalCount
            total_count = data.get('TotalCount', 0)
            err_code = data.get('ErrCode', -1)
            err_msg = data.get('ErrMsg', '')
            
            print(f"[解析] TotalCount: {total_count}, ErrCode: {err_code}, ErrMsg: {err_msg}")
            
            if total_count == 0:
                print(f"[解析] ✗ API返回TotalCount=0，该日期范围内没有数据")
                return None
            
            if err_code != 0:
                print(f"[解析] ✗ API返回错误，ErrCode: {err_code}, ErrMsg: {err_msg}")
                return None
            
            # 提取Data.LSJZList字段（实际数据结构）
            if 'Data' not in data:
                print(f"[解析] ✗ 响应中没有Data字段")
                print(f"[解析] 数据顶级键: {list(data.keys())}")
                return None
            
            data_obj = data['Data']
            print(f"[解析] 找到Data字段，类型: {type(data_obj)}")
            
            if data_obj is None:
                print(f"[解析] ✗ Data字段为null，TotalCount={total_count}")
                return None
            
            # 提取基金类型等信息
            fund_type = ''
            sy_type = ''
            if isinstance(data_obj, dict):
                fund_type_raw = data_obj.get('FundType', '')
                sy_type = data_obj.get('SYType', '')
                # 将基金类型代码转换为中文名称
                if fund_type_raw:
                    fund_type = self._get_fund_type_name(fund_type_raw)
                    print(f"[解析] 基金类型代码: {fund_type_raw}, 转换为: {fund_type}, 收益类型: {sy_type}")
                else:
                    fund_type = sy_type if sy_type else ''
                    print(f"[解析] 基金类型: {fund_type}, 收益类型: {sy_type}")
            
            # 获取LSJZList
            if isinstance(data_obj, dict):
                print(f"[解析] Data是字典，键: {list(data_obj.keys())}")
                lsjz_list = data_obj.get('LSJZList', [])
                if not lsjz_list:
                    print(f"[解析] ✗ LSJZList为空或不存在")
                    print(f"[解析] Data内容: {str(data_obj)[:200]}")
                    return None
            elif isinstance(data_obj, list):
                print(f"[解析] Data是列表格式")
                lsjz_list = data_obj
            else:
                print(f"[解析] ✗ Data字段不是预期格式: {type(data_obj)}")
                return None
            
            # 处理数据列表
            print(f"[解析] 开始处理数据列表，共{len(lsjz_list)}条")
            result = []
            for item in lsjz_list:
                    if not isinstance(item, dict):
                        continue
                    
                    # 东方财富API返回的完整字段：
                    # FSRQ: 日期, DWJZ: 单位净值, LJJZ: 累计净值, JZZZL: 日增长率
                    # SGZT: 申购状态, SHZT: 赎回状态, FHFCZ: 分红/拆分
                    date_str = item.get('FSRQ', '')
                    net_value = item.get('DWJZ', '0')
                    accumulated_value = item.get('LJJZ', '0')  # 累计净值
                    change_pct = item.get('JZZZL', '0')
                    purchase_status = item.get('SGZT', '')  # 申购状态
                    redeem_status = item.get('SHZT', '')  # 赎回状态
                    dividend = item.get('FHFCZ', '')  # 分红/拆分
                    
                    # 处理日期格式
                    if not date_str:
                        continue
                    
                    # 如果日期格式是 2025-11-24，直接使用
                    if '-' in date_str:
                        date_formatted = date_str
                    # 如果日期格式是 20241124，转换为 2024-11-24
                    elif len(date_str) == 8 and date_str.isdigit():
                        date_formatted = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
                    else:
                        date_formatted = date_str
                    
                    try:
                        net_value_float = float(net_value) if net_value and net_value != '' else 0.0
                        accumulated_value_float = float(accumulated_value) if accumulated_value and accumulated_value != '' else net_value_float
                        change_float = float(change_pct) if change_pct and change_pct != '' else 0.0
                        
                        result.append({
                            'date': date_formatted,
                            'net_value': net_value_float,
                            'accumulated_value': accumulated_value_float,  # 累计净值
                            'change': change_float,
                            'purchase_status': purchase_status.strip() if purchase_status else '',  # 申购状态
                            'redeem_status': redeem_status.strip() if redeem_status else '',  # 赎回状态
                            'dividend': dividend.strip() if dividend else ''  # 分红/拆分
                        })
                    except (ValueError, TypeError) as e:
                        print(f"[解析] 解析数据项失败: {e}, 数据: {item}")
                        continue
            
            if len(result) > 0:
                # 按日期排序（从旧到新）
                result.sort(key=lambda x: x['date'])
                print(f"[解析] ✓ 成功解析{len(result)}条数据")
                # 返回包含历史数据和元数据的字典
                return {
                    'history': result,
                    'fund_type': fund_type,
                    'sy_type': sy_type,
                    'total_count': total_count
                }
            else:
                print(f"[解析] ✗ 解析后没有有效数据")
                return None
        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            print(f"响应内容前500字符: {text[:500]}")
            return None
        except Exception as e:
            print(f"解析东方财富历史数据失败: {e}")
            print(f"响应内容前500字符: {text[:500]}")
            import traceback
            traceback.print_exc()
            return None
    
    def _parse_history_data(self, text):
        """解析历史数据（备用方法）"""
        try:
            # 尝试解析JSON格式
            if text.startswith('{') or text.startswith('['):
                import json
                data = json.loads(text)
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
        print(f"[数据获取] ===== 开始获取基金{fund_code}的完整数据 =====")
        
        # 先尝试获取基金信息
        print(f"[数据获取] 步骤1: 获取基金基本信息...")
        info = self.fetch_fund_info(fund_code)
        print(f"[数据获取] 基金信息获取结果: {info is not None}")
        
        # 获取历史数据
        print(f"[数据获取] 步骤2: 获取历史净值数据...")
        history_result = self.fetch_fund_history(fund_code, days)
        
        # 处理新的返回格式（字典）或旧格式（列表）
        history = None
        fund_type_from_api = ''
        sy_type_from_api = ''
        total_count = 0
        
        if history_result:
            if isinstance(history_result, dict) and 'history' in history_result:
                # 新格式：包含历史数据和元数据
                history = history_result['history']
                fund_type_from_api = history_result.get('fund_type', '')
                sy_type_from_api = history_result.get('sy_type', '')
                total_count = history_result.get('total_count', 0)
                print(f"[数据获取] 历史数据获取结果: 成功, 条数: {len(history) if history else 0}")
            elif isinstance(history_result, list):
                # 旧格式：直接是列表
                history = history_result
                print(f"[数据获取] 历史数据获取结果: 成功, 条数: {len(history) if history else 0}")
            else:
                print(f"[数据获取] 历史数据获取结果: 失败, 格式异常")
        else:
            print(f"[数据获取] 历史数据获取结果: 失败")
        
        # 如果无法获取真实数据，使用模拟数据（但会标记）
        use_mock_data = False
        if not history:
            print(f"[数据获取] ⚠️ 注意：基金{fund_code}无法获取真实数据，使用模拟数据进行分析")
            history = self._generate_mock_data(days)
            use_mock_data = True
            print(f"[数据获取] 生成模拟数据，共{len(history)}条")
        
        # 如果信息获取失败，使用历史数据中的最新净值
        if not info:
            info = {
                'code': fund_code,
                'name': f'基金{fund_code}',
                'type': fund_type_from_api or '未知',
                'net_value': history[-1]['net_value'] if history else 1.0,
                'accumulated_value': history[-1].get('accumulated_value', history[-1]['net_value']) if history else 1.0,
                'update_time': history[-1]['date'] if history else datetime.now().strftime('%Y-%m-%d'),
                'is_mock_data': use_mock_data  # 标记是否为模拟数据
            }
        else:
            # 如果历史数据存在，使用历史数据中的最新净值更新
            if history and len(history) > 0:
                info['net_value'] = history[-1]['net_value']
                info['accumulated_value'] = history[-1].get('accumulated_value', history[-1]['net_value'])
                info['update_time'] = history[-1]['date']
                # 更新交易状态
                info['purchase_status'] = history[-1].get('purchase_status', '')
                info['redeem_status'] = history[-1].get('redeem_status', '')
            # 如果API返回了基金类型，使用API的类型
            if fund_type_from_api:
                info['type'] = fund_type_from_api
            info['is_mock_data'] = use_mock_data
        
        return {
            'info': info,
            'history': history,
            'is_mock_data': use_mock_data,
            'total_count': total_count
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

