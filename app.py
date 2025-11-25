# -*- coding: utf-8 -*-
"""
Flask主应用
"""
from flask import Flask, render_template, jsonify, request
from data_fetcher import FundDataFetcher
from timing_advisor import TimingAdvisor
from risk_profiles import RiskProfileManager
from config import DEBUG, PORT, HOST

app = Flask(__name__)

# 初始化管理器
data_fetcher = FundDataFetcher()
profile_manager = RiskProfileManager()


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/api/analyze/<fund_code>')
def analyze_fund(fund_code):
    """
    分析基金买入/卖出时机
    :param fund_code: 基金代码
    :return: JSON格式的分析结果
    """
    try:
        print(f"\n{'='*60}")
        print(f"收到分析请求，基金代码: {fund_code}")
        print(f"{'='*60}")
        
        # 获取基金数据
        print(f"开始获取基金数据...")
        fund_data = data_fetcher.get_fund_data(fund_code, days=365)
        
        print(f"获取结果: fund_data = {fund_data is not None}")
        if fund_data:
            print(f"  - 历史数据条数: {len(fund_data.get('history', [])) if fund_data.get('history') else 0}")
            print(f"  - 是否模拟数据: {fund_data.get('is_mock_data', False)}")
        
        if not fund_data or not fund_data.get('history'):
            print(f"错误: 无法获取基金数据")
            return jsonify({'error': '无法获取基金数据，请检查基金代码是否正确'}), 400
        
        # 进行分析
        print(f"开始进行技术分析...")
        advisor = TimingAdvisor(fund_data)
        result = advisor.analyze()
        print(f"分析完成")
        
        # 添加原始数据到返回结果中
        result['fund_info'] = fund_data.get('info', {})
        result['history_data'] = fund_data.get('history', [])
        result['is_mock_data'] = fund_data.get('is_mock_data', False)
        
        print(f"返回结果，是否模拟数据: {result.get('is_mock_data', False)}")
        print(f"{'='*60}\n")
        
        return jsonify(result)
    
    except Exception as e:
        print(f"\n错误: 分析基金失败: {str(e)}")
        import traceback
        traceback.print_exc()
        app.logger.error(f'分析基金失败: {str(e)}', exc_info=True)
        return jsonify({'error': f'分析失败：{str(e)}'}), 500


@app.route('/api/profiles', methods=['GET'])
def get_profiles():
    """获取所有投资风格配置"""
    try:
        profiles = profile_manager.get_profile_list()
        return jsonify({'profiles': profiles})
    except Exception as e:
        app.logger.error(f'获取配置列表失败: {str(e)}', exc_info=True)
        return jsonify({'error': f'获取配置列表失败：{str(e)}'}), 500


@app.route('/api/profiles/<profile_id>', methods=['GET'])
def get_profile(profile_id):
    """获取指定投资风格配置"""
    try:
        profile = profile_manager.get_profile(profile_id)
        if not profile:
            return jsonify({'error': '配置不存在'}), 404
        return jsonify({'profile': profile})
    except Exception as e:
        app.logger.error(f'获取配置失败: {str(e)}', exc_info=True)
        return jsonify({'error': f'获取配置失败：{str(e)}'}), 500


@app.route('/api/profiles', methods=['POST'])
def create_profile():
    """创建新的投资风格配置"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请求数据无效'}), 400
        
        name = data.get('name')
        equity_fund = data.get('equity_fund')
        bond_fund = data.get('bond_fund')
        deposit_insurance = data.get('deposit_insurance')
        
        if not all([name, equity_fund is not None, bond_fund is not None, deposit_insurance is not None]):
            return jsonify({'error': '缺少必需字段'}), 400
        
        profile_id = profile_manager.create_custom_profile(
            name, equity_fund, bond_fund, deposit_insurance
        )
        
        if not profile_id:
            return jsonify({'error': '创建配置失败，请检查数据格式'}), 400
        
        return jsonify({'profile_id': profile_id, 'message': '配置创建成功'})
    
    except Exception as e:
        app.logger.error(f'创建配置失败: {str(e)}', exc_info=True)
        return jsonify({'error': f'创建配置失败：{str(e)}'}), 500


@app.route('/api/profiles/<profile_id>', methods=['PUT'])
def update_profile(profile_id):
    """更新投资风格配置"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': '请求数据无效'}), 400
        
        profile_data = {
            'name': data.get('name'),
            'equity_fund': data.get('equity_fund'),
            'bond_fund': data.get('bond_fund'),
            'deposit_insurance': data.get('deposit_insurance')
        }
        
        if not all(profile_data.values()):
            return jsonify({'error': '缺少必需字段'}), 400
        
        success = profile_manager.update_profile(profile_id, profile_data)
        
        if not success:
            return jsonify({'error': '更新配置失败，请检查数据格式或配置是否存在'}), 400
        
        return jsonify({'message': '配置更新成功'})
    
    except Exception as e:
        app.logger.error(f'更新配置失败: {str(e)}', exc_info=True)
        return jsonify({'error': f'更新配置失败：{str(e)}'}), 500


@app.route('/api/profiles/<profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    """删除投资风格配置"""
    try:
        success = profile_manager.delete_profile(profile_id)
        
        if not success:
            return jsonify({'error': '删除失败，配置不存在或为默认配置'}), 400
        
        return jsonify({'message': '配置删除成功'})
    
    except Exception as e:
        app.logger.error(f'删除配置失败: {str(e)}', exc_info=True)
        return jsonify({'error': f'删除配置失败：{str(e)}'}), 500


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'error': '接口不存在'}), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({'error': '服务器内部错误'}), 500


if __name__ == '__main__':
    import sys
    # 确保输出不被缓冲
    sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None
    
    print(f'\n{"="*60}')
    print(f'基金投资建议系统')
    print(f'{"="*60}')
    print(f'服务器启动在 http://127.0.0.1:{PORT}')
    print(f'局域网访问: http://{HOST}:{PORT}')
    print(f'调试模式: {"开启" if DEBUG else "关闭"}')
    print(f'{"="*60}\n')
    print(f'等待请求...\n')
    print(f'提示: 所有API请求和数据处理日志都会显示在这里\n')
    
    app.run(debug=DEBUG, host=HOST, port=PORT)

