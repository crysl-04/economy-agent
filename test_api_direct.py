# -*- coding: utf-8 -*-
"""
直接测试基金API
使用方法：python test_api_direct.py [基金代码]
例如：python test_api_direct.py 018409
"""
import requests
import json
import re
import sys
import os
from datetime import datetime, timedelta

# 设置Windows控制台编码
if sys.platform == 'win32':
    try:
        os.system('chcp 65001 >nul 2>&1')  # 设置为UTF-8
    except:
        pass

def test_fund_api(fund_code):
    """测试基金API"""
    print("=" * 60)
    print(f"测试基金代码: {fund_code}")
    print("=" * 60)
    
    # 设置日期范围
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
    
    # API地址和参数
    url = "http://api.fund.eastmoney.com/f10/lsjz"
    params = {
        'callback': 'jQuery',
        'fundCode': fund_code,
        'pageIndex': 1,
        'pageSize': 100,
        'startDate': start_date,
        'endDate': end_date,
        '_': int(datetime.now().timestamp() * 1000)
    }
    headers = {
        'Referer': f'http://fund.eastmoney.com/{fund_code}.html',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    print(f"\n【请求信息】")
    print(f"URL: {url}")
    print(f"日期范围: {start_date} 至 {end_date}")
    print(f"参数: {params}")
    print(f"\n【开始请求...】")
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        print(f"\n【响应信息】")
        print(f"HTTP状态码: {response.status_code}")
        print(f"响应长度: {len(response.text)} 字符")
        
        if response.status_code != 200:
            print(f"[X] HTTP请求失败！")
            return False
        
        # 显示响应内容（前1000字符）
        print(f"\n【响应内容（前1000字符）】")
        print("-" * 60)
        try:
            print(response.text[:1000])
        except:
            print(response.text[:1000].encode('utf-8', errors='ignore').decode('utf-8', errors='ignore'))
        print("-" * 60)
        
        # 尝试解析JSON
        print(f"\n【解析JSON...】")
        text = response.text
        
        # 提取JSON部分
        json_match = re.search(r'jQuery\s*\(?\s*(\{.*\})\s*\)?;?\s*$', text, re.DOTALL)
        if not json_match:
            json_match = re.search(r'(\{.*"Data".*\})', text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                print("[X] 无法提取JSON部分")
                print("响应格式可能不正确")
                return False
        else:
            json_str = json_match.group(1)
        
        print("[OK] 成功提取JSON部分")
        
        # 解析JSON
        try:
            data = json.loads(json_str)
            print("[OK] JSON解析成功")
        except json.JSONDecodeError as e:
            print(f"[X] JSON解析失败: {e}")
            print(f"提取的JSON字符串（前500字符）:")
            try:
                print(json_str[:500])
            except:
                print(json_str[:500].encode('utf-8', errors='ignore').decode('utf-8', errors='ignore'))
            return False
        
        # 检查数据结构
        print(f"\n【数据结构】")
        print(f"顶级键: {list(data.keys())}")
        
        if 'Data' not in data:
            print("[X] 响应中没有'Data'字段")
            try:
                print(f"完整响应结构: {json.dumps(data, indent=2, ensure_ascii=False)[:500]}")
            except:
                pass
            return False
        
        data_obj = data['Data']
        print(f"Data类型: {type(data_obj)}")
        
        if isinstance(data_obj, dict):
            print(f"Data中的键: {list(data_obj.keys())}")
            
            if 'LSJZList' in data_obj:
                lsjz_list = data_obj['LSJZList']
                print(f"[OK] 找到LSJZList，包含 {len(lsjz_list)} 条数据")
                
                if len(lsjz_list) > 0:
                    print(f"\n【数据示例】")
                    print("第一条数据:")
                    try:
                        print(json.dumps(lsjz_list[0], indent=2, ensure_ascii=False))
                    except:
                        print(str(lsjz_list[0]))
                    
                    print(f"\n最后一条数据:")
                    try:
                        print(json.dumps(lsjz_list[-1], indent=2, ensure_ascii=False))
                    except:
                        print(str(lsjz_list[-1]))
                    
                    # 解析并格式化数据
                    print(f"\n【格式化后的数据】")
                    print("-" * 60)
                    for i, item in enumerate(lsjz_list[:5], 1):  # 只显示前5条
                        date_str = item.get('FSRQ', '')
                        net_value = item.get('DWJZ', '0')
                        change_pct = item.get('JZZZL', '0')
                        print(f"{i}. 日期: {date_str}, 净值: {net_value}, 涨跌幅: {change_pct}%")
                    
                    if len(lsjz_list) > 5:
                        print(f"... (还有 {len(lsjz_list) - 5} 条数据)")
                    
                    print("-" * 60)
                    print(f"\n[OK] 成功！共获取 {len(lsjz_list)} 条数据")
                    return True
                else:
                    print("[X] LSJZList为空，没有数据")
                    return False
            else:
                print("[X] Data中没有'LSJZList'字段")
                try:
                    print(f"Data内容: {json.dumps(data_obj, indent=2, ensure_ascii=False)[:500]}")
                except:
                    print(str(data_obj)[:500])
                return False
        else:
            print(f"[X] Data不是字典类型，而是: {type(data_obj)}")
            return False
            
    except requests.exceptions.Timeout:
        print("[X] 请求超时！")
        return False
    except requests.exceptions.ConnectionError:
        print("[X] 连接错误！请检查网络连接")
        return False
    except Exception as e:
        print(f"[X] 发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # 获取基金代码
    if len(sys.argv) > 1:
        fund_code = sys.argv[1]
    else:
        fund_code = input("请输入基金代码（如018409）: ").strip()
    
    if not fund_code or not fund_code.isdigit() or len(fund_code) != 6:
        print("[X] 基金代码必须是6位数字")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("基金API测试工具")
    print("=" * 60)
    
    success = test_fund_api(fund_code)
    
    print("\n" + "=" * 60)
    if success:
        print("[OK] 测试成功！API可以正常获取数据")
    else:
        print("[X] 测试失败！请检查上面的错误信息")
    print("=" * 60)

