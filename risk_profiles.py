# -*- coding: utf-8 -*-
"""
风险偏好配置模块
管理预设配置和自定义配置
"""
import os
from utils import save_json, load_json, ensure_dirs
from config import DATA_DIR


class RiskProfileManager:
    """风险偏好配置管理器"""
    
    def __init__(self):
        self.profiles_file = os.path.join(DATA_DIR, 'risk_profiles.json')
        ensure_dirs()
        self._init_default_profiles()
    
    def _init_default_profiles(self):
        """初始化默认配置"""
        if not os.path.exists(self.profiles_file):
            default_profiles = {
                'conservative': {
                    'name': '保守型',
                    'equity_fund': 10,  # 权益类基金
                    'bond_fund': 60,    # 债基/R2、R3理财
                    'deposit_insurance': 30  # 存款/保险
                },
                'moderate': {
                    'name': '稳健型',
                    'equity_fund': 20,
                    'bond_fund': 50,
                    'deposit_insurance': 30
                },
                'aggressive': {
                    'name': '积极型',
                    'equity_fund': 40,
                    'bond_fund': 40,
                    'deposit_insurance': 20
                }
            }
            save_json(default_profiles, self.profiles_file)
    
    def get_all_profiles(self):
        """获取所有配置"""
        profiles = load_json(self.profiles_file)
        if not profiles:
            self._init_default_profiles()
            profiles = load_json(self.profiles_file)
        return profiles or {}
    
    def get_profile(self, profile_id):
        """获取指定配置"""
        profiles = self.get_all_profiles()
        return profiles.get(profile_id)
    
    def save_profile(self, profile_id, profile_data):
        """
        保存配置
        :param profile_id: 配置ID
        :param profile_data: 配置数据，格式：{'name': '名称', 'equity_fund': 20, 'bond_fund': 50, 'deposit_insurance': 30}
        """
        profiles = self.get_all_profiles()
        
        # 验证配置数据
        if not self._validate_profile(profile_data):
            return False
        
        profiles[profile_id] = profile_data
        save_json(profiles, self.profiles_file)
        return True
    
    def delete_profile(self, profile_id):
        """删除配置（不能删除默认配置）"""
        if profile_id in ['conservative', 'moderate', 'aggressive']:
            return False  # 不能删除默认配置
        
        profiles = self.get_all_profiles()
        if profile_id in profiles:
            del profiles[profile_id]
            save_json(profiles, self.profiles_file)
            return True
        return False
    
    def update_profile(self, profile_id, profile_data):
        """更新配置"""
        profiles = self.get_all_profiles()
        if profile_id not in profiles:
            return False
        
        # 验证配置数据
        if not self._validate_profile(profile_data):
            return False
        
        profiles[profile_id] = profile_data
        save_json(profiles, self.profiles_file)
        return True
    
    def _validate_profile(self, profile_data):
        """验证配置数据"""
        required_fields = ['name', 'equity_fund', 'bond_fund', 'deposit_insurance']
        
        # 检查必需字段
        for field in required_fields:
            if field not in profile_data:
                return False
        
        # 检查数值范围
        equity = profile_data['equity_fund']
        bond = profile_data['bond_fund']
        deposit = profile_data['deposit_insurance']
        
        # 检查是否为数字
        try:
            equity = float(equity)
            bond = float(bond)
            deposit = float(deposit)
        except:
            return False
        
        # 检查总和是否为100（允许小误差）
        total = equity + bond + deposit
        if abs(total - 100) > 0.01:
            return False
        
        # 检查是否在合理范围内
        if equity < 0 or bond < 0 or deposit < 0:
            return False
        if equity > 100 or bond > 100 or deposit > 100:
            return False
        
        return True
    
    def create_custom_profile(self, name, equity_fund, bond_fund, deposit_insurance):
        """
        创建自定义配置
        :param name: 配置名称
        :param equity_fund: 权益类基金比例
        :param bond_fund: 债基比例
        :param deposit_insurance: 存款/保险比例
        :return: 配置ID，如果失败返回None
        """
        profile_data = {
            'name': name,
            'equity_fund': equity_fund,
            'bond_fund': bond_fund,
            'deposit_insurance': deposit_insurance
        }
        
        if not self._validate_profile(profile_data):
            return None
        
        # 生成配置ID
        import time
        profile_id = f"custom_{int(time.time())}"
        
        if self.save_profile(profile_id, profile_data):
            return profile_id
        return None
    
    def get_profile_list(self):
        """获取配置列表（用于前端显示）"""
        profiles = self.get_all_profiles()
        result = []
        
        for profile_id, profile_data in profiles.items():
            result.append({
                'id': profile_id,
                'name': profile_data.get('name', ''),
                'equity_fund': profile_data.get('equity_fund', 0),
                'bond_fund': profile_data.get('bond_fund', 0),
                'deposit_insurance': profile_data.get('deposit_insurance', 0)
            })
        
        return result

