// 页面切换
document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const page = btn.dataset.page;
        switchPage(page);
        
        // 更新按钮状态
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
    });
});

function switchPage(page) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    document.getElementById(`${page}-page`).classList.add('active');
    
    if (page === 'profile') {
        loadProfiles();
    }
}

// 买入/卖出时机分析
document.getElementById('analyze-btn').addEventListener('click', analyzeFund);

document.getElementById('fund-code').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        analyzeFund();
    }
});

async function analyzeFund() {
    const fundCode = document.getElementById('fund-code').value.trim();
    
    if (!fundCode) {
        showError('请输入基金代码');
        return;
    }
    
    if (!/^\d{6}$/.test(fundCode)) {
        showError('基金代码应为6位数字');
        return;
    }
    
    // 显示加载状态
    document.getElementById('loading').style.display = 'block';
    document.getElementById('analysis-result').style.display = 'none';
    document.getElementById('error-message').style.display = 'none';
    
    try {
        const response = await fetch(`/api/analyze/${fundCode}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '分析失败');
        }
        
        displayAnalysisResult(data);
    } catch (error) {
        showError(error.message || '分析失败，请稍后重试');
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

function displayAnalysisResult(data) {
    const resultDiv = document.getElementById('analysis-result');
    resultDiv.style.display = 'block';
    
    // 显示基金基本信息
    displayFundInfo(data.fund_info);
    
    // 显示历史数据
    displayHistoryData(data.history_data);
    
    // 显示建议
    const adviceSection = document.getElementById('advice-section');
    const advice = data.advice;
    const adviceClass = advice.type.replace('_', '-');
    
    adviceSection.className = `advice-section ${adviceClass}`;
    adviceSection.innerHTML = `
        <h4>${advice.text}</h4>
        <p>${advice.detail}</p>
        <p style="margin-top: 10px; font-size: 14px; color: #666;">
            买入得分：${advice.buy_score} | 卖出得分：${advice.sell_score} | 综合评分：${data.score}/100
        </p>
    `;
    
    // 显示技术指标
    const indicatorsSection = document.getElementById('indicators-section');
    const indicators = data.indicators;
    let indicatorsHtml = '<h4>技术指标</h4>';
    
    if (indicators.current_price) {
        indicatorsHtml += `<div class="indicator-item"><span>当前净值</span><span>${indicators.current_price.toFixed(4)}</span></div>`;
    }
    if (indicators.RSI) {
        indicatorsHtml += `<div class="indicator-item"><span>RSI</span><span>${indicators.RSI.toFixed(2)}</span></div>`;
    }
    if (indicators.MA5) {
        indicatorsHtml += `<div class="indicator-item"><span>MA5</span><span>${indicators.MA5.toFixed(4)}</span></div>`;
    }
    if (indicators.MA10) {
        indicatorsHtml += `<div class="indicator-item"><span>MA10</span><span>${indicators.MA10.toFixed(4)}</span></div>`;
    }
    if (indicators.MA20) {
        indicatorsHtml += `<div class="indicator-item"><span>MA20</span><span>${indicators.MA20.toFixed(4)}</span></div>`;
    }
    if (indicators.MACD_DIF !== undefined) {
        indicatorsHtml += `<div class="indicator-item"><span>MACD DIF</span><span>${indicators.MACD_DIF.toFixed(4)}</span></div>`;
    }
    
    indicatorsSection.innerHTML = indicatorsHtml;
    
    // 显示趋势
    const trendSection = document.getElementById('trend-section');
    const trend = data.trend.trend;
    const sr = data.trend.support_resistance;
    
    let trendHtml = '<h4>趋势分析</h4>';
    trendHtml += `<div class="indicator-item"><span>短期趋势</span><span>${translateTrend(trend.short_term)}</span></div>`;
    trendHtml += `<div class="indicator-item"><span>中期趋势</span><span>${translateTrend(trend.medium_term)}</span></div>`;
    trendHtml += `<div class="indicator-item"><span>趋势强度</span><span>${trend.trend_strength}/100</span></div>`;
    
    if (sr.support) {
        trendHtml += `<div class="indicator-item"><span>支撑位</span><span>${sr.support.toFixed(4)}</span></div>`;
    }
    if (sr.resistance) {
        trendHtml += `<div class="indicator-item"><span>阻力位</span><span>${sr.resistance.toFixed(4)}</span></div>`;
    }
    
    trendSection.innerHTML = trendHtml;
    
    // 显示详情
    const detailsSection = document.getElementById('details-section');
    detailsSection.innerHTML = `<h4>分析详情</h4><pre style="white-space: pre-wrap; font-family: inherit;">${data.details}</pre>`;
}

function translateTrend(trend) {
    const map = {
        'up': '上升',
        'down': '下降',
        'sideways': '震荡',
        'unknown': '未知'
    };
    return map[trend] || '未知';
}

function displayFundInfo(fundInfo) {
    const infoSection = document.getElementById('fund-info-section');
    if (!fundInfo) {
        infoSection.style.display = 'none';
        return;
    }
    
    const isMockData = fundInfo.is_mock_data || false;
    const mockWarning = isMockData ? 
        '<div style="background: #fff3cd; padding: 10px; border-radius: 5px; margin-top: 10px; border-left: 4px solid #ffc107;">' +
        '<strong>⚠️ 注意：</strong>无法获取该基金的真实数据，当前显示的是模拟数据，仅供参考。' +
        '</div>' : '';
    
    // 处理交易状态显示
    const purchaseStatus = fundInfo.purchase_status || '';
    const redeemStatus = fundInfo.redeem_status || '';
    
    function getStatusColor(status) {
        if (!status) return '#666';
        if (status.includes('开放')) return '#28a745';
        if (status.includes('限制')) return '#ffc107';
        if (status.includes('暂停')) return '#dc3545';
        return '#666';
    }
    
    const purchaseStatusHtml = purchaseStatus ? 
        `<div class="fund-info-item">
            <span>申购状态：</span>
            <span style="color: ${getStatusColor(purchaseStatus)}; font-weight: bold;">${purchaseStatus}</span>
        </div>` : '';
    
    const redeemStatusHtml = redeemStatus ? 
        `<div class="fund-info-item">
            <span>赎回状态：</span>
            <span style="color: ${getStatusColor(redeemStatus)}; font-weight: bold;">${redeemStatus}</span>
        </div>` : '';
    
    // 累计净值显示
    const accumulatedValueHtml = fundInfo.accumulated_value ? 
        `<div class="fund-info-item">
            <span>累计净值：</span>
            <span><strong>${fundInfo.accumulated_value.toFixed(4)}</strong></span>
        </div>` : '';
    
    infoSection.style.display = 'block';
    infoSection.innerHTML = `
        <h4>基金基本信息</h4>
        <div class="fund-info-item">
            <span>基金代码：</span>
            <span><strong>${fundInfo.code || '未知'}</strong></span>
        </div>
     
        <div class="fund-info-item">
            <span>基金类型：</span>
            <span>${fundInfo.type || '未知'}</span>
        </div>
        <div class="fund-info-item">
            <span>单位净值：</span>
            <span><strong>${fundInfo.net_value ? fundInfo.net_value.toFixed(4) : '未知'}</strong></span>
        </div>
        ${accumulatedValueHtml}
        <div class="fund-info-item">
            <span>更新日期：</span>
            <span>${fundInfo.update_time || '未知'}</span>
        </div>
        ${purchaseStatusHtml}
        ${redeemStatusHtml}
        ${mockWarning}
    `;
}

function displayHistoryData(historyData) {
    if (!historyData || historyData.length === 0) {
        document.getElementById('data-section').style.display = 'none';
        return;
    }
    
    // 显示数据统计
    displayDataStats(historyData);
    
    // 显示数据表格
    displayDataTable(historyData);
    
    // 绑定切换按钮（移除旧的事件监听器，添加新的）
    const toggleBtn = document.getElementById('toggle-data-btn');
    const dataContent = document.getElementById('data-content');
    
    // 克隆节点以移除所有事件监听器
    const newToggleBtn = toggleBtn.cloneNode(true);
    toggleBtn.parentNode.replaceChild(newToggleBtn, toggleBtn);
    
    newToggleBtn.addEventListener('click', () => {
        if (dataContent.style.display === 'none') {
            dataContent.style.display = 'block';
            newToggleBtn.textContent = '隐藏数据';
        } else {
            dataContent.style.display = 'none';
            newToggleBtn.textContent = '显示数据';
        }
    });
}

function displayDataStats(historyData) {
    const statsDiv = document.getElementById('data-stats');
    
    // 计算统计数据
    const values = historyData.map(d => d.net_value).filter(v => v);
    const changes = historyData.map(d => d.change).filter(c => c !== undefined);
    
    const maxValue = Math.max(...values);
    const minValue = Math.min(...values);
    const avgValue = values.reduce((a, b) => a + b, 0) / values.length;
    const maxChange = Math.max(...changes);
    const minChange = Math.min(...changes);
    
    statsDiv.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">数据天数</span>
            <span class="stat-value">${historyData.length}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">最高净值</span>
            <span class="stat-value">${maxValue.toFixed(4)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">最低净值</span>
            <span class="stat-value">${minValue.toFixed(4)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">平均净值</span>
            <span class="stat-value">${avgValue.toFixed(4)}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">最大涨幅</span>
            <span class="stat-value" style="color: #28a745;">+${maxChange.toFixed(2)}%</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">最大跌幅</span>
            <span class="stat-value" style="color: #dc3545;">${minChange.toFixed(2)}%</span>
        </div>
    `;
}

function displayDataTable(historyData) {
    const tbody = document.getElementById('data-table-body');
    tbody.innerHTML = '';
    
    // 只显示最近100条数据，避免表格过长
    const displayData = historyData.slice(-100).reverse();
    
    function getStatusColor(status) {
        if (!status) return '#666';
        if (status.includes('开放')) return '#28a745';
        if (status.includes('限制')) return '#ffc107';
        if (status.includes('暂停')) return '#dc3545';
        return '#666';
    }
    
    displayData.forEach(item => {
        const row = document.createElement('tr');
        const changeClass = item.change >= 0 ? 'positive' : 'negative';
        const changeColor = item.change >= 0 ? '#28a745' : '#dc3545';
        const changeSign = item.change >= 0 ? '+' : '';
        
        const accumulatedValue = item.accumulated_value !== undefined ? item.accumulated_value.toFixed(4) : item.net_value.toFixed(4);
        const purchaseStatus = item.purchase_status || '-';
        const redeemStatus = item.redeem_status || '-';
        
        row.innerHTML = `
            <td>${item.date}</td>
            <td>${item.net_value.toFixed(4)}</td>
            <td>${accumulatedValue}</td>
            <td style="color: ${changeColor}; font-weight: bold;">
                ${changeSign}${item.change.toFixed(2)}%
            </td>
            <td style="color: ${getStatusColor(purchaseStatus)}; font-size: 12px;">${purchaseStatus}</td>
            <td style="color: ${getStatusColor(redeemStatus)}; font-size: 12px;">${redeemStatus}</td>
        `;
        tbody.appendChild(row);
    });
    
    if (historyData.length > 100) {
        const infoRow = document.createElement('tr');
        infoRow.innerHTML = `
            <td colspan="6" style="text-align: center; color: #666; font-style: italic;">
                仅显示最近100条数据，共${historyData.length}条
            </td>
        `;
        tbody.appendChild(infoRow);
    }
}

function showError(message) {
    const errorDiv = document.getElementById('error-message');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}

// 投资风格配置
let currentEditingProfile = null;

document.getElementById('add-custom-btn').addEventListener('click', () => {
    showProfileForm();
});

document.getElementById('cancel-profile-btn').addEventListener('click', () => {
    hideProfileForm();
});

document.getElementById('save-profile-btn').addEventListener('click', saveProfile);

// 监听比例输入变化
['equity-fund', 'bond-fund', 'deposit-insurance'].forEach(id => {
    document.getElementById(id).addEventListener('input', updateTotalPercent);
});

function updateTotalPercent() {
    const equity = parseFloat(document.getElementById('equity-fund').value) || 0;
    const bond = parseFloat(document.getElementById('bond-fund').value) || 0;
    const deposit = parseFloat(document.getElementById('deposit-insurance').value) || 0;
    
    const total = equity + bond + deposit;
    const totalSpan = document.getElementById('total-percent');
    totalSpan.textContent = `总计：${total.toFixed(1)}%`;
    
    if (Math.abs(total - 100) < 0.01) {
        totalSpan.className = 'total-percent valid';
    } else {
        totalSpan.className = 'total-percent invalid';
    }
}

async function loadProfiles() {
    try {
        const response = await fetch('/api/profiles');
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '加载失败');
        }
        
        displayProfiles(data.profiles);
    } catch (error) {
        console.error('加载配置失败:', error);
    }
}

function displayProfiles(profiles) {
    const presetDiv = document.getElementById('preset-profiles');
    const customDiv = document.getElementById('custom-profiles');
    
    presetDiv.innerHTML = '';
    customDiv.innerHTML = '';
    
    profiles.forEach(profile => {
        const isPreset = ['conservative', 'moderate', 'aggressive'].includes(profile.id);
        const targetDiv = isPreset ? presetDiv : customDiv;
        
        const profileItem = document.createElement('div');
        profileItem.className = 'profile-item';
        profileItem.innerHTML = `
            <h4>${profile.name}</h4>
            <div class="profile-detail">权益类基金：${profile.equity_fund}%</div>
            <div class="profile-detail">债基/R2、R3理财：${profile.bond_fund}%</div>
            <div class="profile-detail">存款/保险：${profile.deposit_insurance}%</div>
            <div class="profile-actions">
                <button class="btn btn-secondary" onclick="editProfile('${profile.id}')">编辑</button>
                ${!isPreset ? `<button class="btn btn-secondary" onclick="deleteProfile('${profile.id}')">删除</button>` : ''}
            </div>
        `;
        
        targetDiv.appendChild(profileItem);
    });
}

async function editProfile(profileId) {
    try {
        const response = await fetch(`/api/profiles/${profileId}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '加载失败');
        }
        
        currentEditingProfile = profileId;
        showProfileForm(data.profile);
    } catch (error) {
        alert('加载配置失败：' + error.message);
    }
}

async function deleteProfile(profileId) {
    if (!confirm('确定要删除这个配置吗？')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/profiles/${profileId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '删除失败');
        }
        
        loadProfiles();
    } catch (error) {
        alert('删除失败：' + error.message);
    }
}

function showProfileForm(profile = null) {
    const form = document.getElementById('profile-form');
    form.style.display = 'block';
    
    if (profile) {
        document.getElementById('profile-name').value = profile.name;
        document.getElementById('equity-fund').value = profile.equity_fund;
        document.getElementById('bond-fund').value = profile.bond_fund;
        document.getElementById('deposit-insurance').value = profile.deposit_insurance;
    } else {
        document.getElementById('profile-name').value = '';
        document.getElementById('equity-fund').value = '';
        document.getElementById('bond-fund').value = '';
        document.getElementById('deposit-insurance').value = '';
    }
    
    updateTotalPercent();
}

function hideProfileForm() {
    document.getElementById('profile-form').style.display = 'none';
    currentEditingProfile = null;
}

async function saveProfile() {
    const name = document.getElementById('profile-name').value.trim();
    const equity = parseFloat(document.getElementById('equity-fund').value);
    const bond = parseFloat(document.getElementById('bond-fund').value);
    const deposit = parseFloat(document.getElementById('deposit-insurance').value);
    
    if (!name) {
        alert('请输入配置名称');
        return;
    }
    
    if (isNaN(equity) || isNaN(bond) || isNaN(deposit)) {
        alert('请输入有效的比例数值');
        return;
    }
    
    const total = equity + bond + deposit;
    if (Math.abs(total - 100) > 0.01) {
        alert('比例总和必须等于100%');
        return;
    }
    
    const profileData = {
        name: name,
        equity_fund: equity,
        bond_fund: bond,
        deposit_insurance: deposit
    };
    
    try {
        let response;
        if (currentEditingProfile) {
            // 更新现有配置
            response = await fetch(`/api/profiles/${currentEditingProfile}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(profileData)
            });
        } else {
            // 创建新配置
            response = await fetch('/api/profiles', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(profileData)
            });
        }
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '保存失败');
        }
        
        hideProfileForm();
        loadProfiles();
    } catch (error) {
        alert('保存失败：' + error.message);
    }
}

// 将函数暴露到全局作用域
window.editProfile = editProfile;
window.deleteProfile = deleteProfile;

