# 基金投资建议系统

## 项目简介

本系统是一个基于Web的基金投资分析工具，主要帮助用户分析已有基金的买入/卖出时机，并提供投资风格配置管理功能。系统通过获取基金历史数据，运用多种技术指标进行综合分析，为用户提供专业的投资建议。

## 核心功能

### 功能一：买入/卖出时机建议

**功能描述**：
- 用户输入基金代码（如客户经理推荐的基金）
- 系统自动获取基金历史数据
- 通过多种技术指标综合分析，给出买入/卖出/观望建议

**技术指标**：
- 移动平均线（MA5、MA10、MA20、MA60）
- 相对强弱指标（RSI）
- MACD指标
- 布林带（Bollinger Bands）

**建议逻辑**：
- **买入信号**：RSI超卖 + 趋势向上 + 价格接近支撑位，或MACD金叉 + 价格突破MA20等
- **卖出信号**：RSI超买 + 趋势转弱 + 价格接近阻力位，或MACD死叉 + 价格跌破MA20等
- **建议强度**：强烈建议 / 一般建议 / 观望

### 功能二：投资风格配置管理

**功能描述**：
- 管理个人投资风格配置
- 与买入/卖出时机建议功能完全独立，互不影响

**预设配置**：
- **保守型**：可自定义比例（如：10%权益类基金，60%债基/R2、R3理财，30%存款/保险）
- **稳健型**：可自定义比例（如：20%权益类基金，50%债基/R2、R3理财，30%存款/保险）
- **积极型**：可自定义比例（如：40%权益类基金，40%债基/R2、R3理财，20%存款/保险）

**自定义功能**：
- 可自由设置各类资产比例
- 可保存多个配置方案
- 可编辑和删除已有配置

## 技术架构

- **后端**：Python + Flask
- **前端**：HTML + CSS + JavaScript（原生）
- **数据来源**：天天基金网API + 东方财富API
- **数据分析**：pandas, numpy

## 安装和运行

### 方式一：使用Conda环境（推荐）

#### 1. 创建conda环境

**Windows系统：**
```bash
# 方式1：使用环境配置文件（推荐）
conda env create -f environment.yml

# 方式2：手动创建
conda create -n economy python=3.10
conda activate economy
# 使用国内镜像源加快下载速度
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**Linux/Mac系统：**
```bash
# 方式1：使用环境配置文件（推荐）
conda env create -f environment.yml

# 方式2：手动创建
conda create -n economy python=3.10
conda activate economy
# 使用国内镜像源加快下载速度
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 2. 激活环境

```bash
conda activate economy
```

#### 3. 运行应用

**方式1：使用启动脚本（推荐）**

Windows系统：
```bash
run.bat
```

Linux/Mac系统：
```bash
chmod +x run.sh
./run.sh
```

**方式2：手动运行**
```bash
conda activate economy
python app.py
```

#### 4. 访问系统

打开浏览器访问：`http://localhost:5001`

**注意**：默认端口为5001，如果5001端口也被占用，可以：
- 修改 `config.py` 中的 `PORT` 值
- 或通过环境变量设置：`set PORT=8080`（Windows）或 `export PORT=8080`（Linux/Mac）

#### 5. 退出环境（使用完毕后）

```bash
conda deactivate
```

### 方式二：直接使用pip（不推荐，可能影响系统环境）

#### 1. 安装依赖（使用国内镜像源，加快下载速度）

**使用清华大学镜像源（推荐）：**
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**其他可选镜像源：**
```bash
# 阿里云镜像
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/

# 中科大镜像
pip install -r requirements.txt -i https://pypi.mirrors.ustc.edu.cn/simple/

# 豆瓣镜像
pip install -r requirements.txt -i https://pypi.douban.com/simple/
```

**配置永久镜像源（推荐）：**
- Windows：创建 `%APPDATA%\pip\pip.ini` 文件，内容参考项目根目录的 `pip.conf`
- Linux/Mac：创建 `~/.pip/pip.conf` 文件，内容参考项目根目录的 `pip.conf`

配置后可直接使用：
```bash
pip install -r requirements.txt
```

#### 2. 运行应用

```bash
python app.py
```

#### 3. 访问系统

打开浏览器访问：`http://localhost:5001`

**注意**：默认端口为5001，如果5001端口也被占用，可以：
- 修改 `config.py` 中的 `PORT` 值
- 或通过环境变量设置：`set PORT=8080`（Windows）或 `export PORT=8080`（Linux/Mac）

## 快速测试API

如果遇到数据获取问题，可以使用测试工具直接测试API：

```bash
# 测试基金代码018409
python test_api_direct.py 018409

# 或者测试其他代码
python test_api_direct.py 000001
```

详细说明请参考 `API测试说明.md`

## 使用说明

### 买入/卖出时机分析

1. 在首页选择"买入/卖出时机分析"
2. 输入基金代码（如：000001）
   - **常用基金代码**：
     - `000001` - 华夏成长混合
     - `110022` - 易方达消费行业股票
     - `510050` - 华夏上证50ETF
     - `001717` - 工银瑞信前沿医疗股票A
   - 更多代码请参考 `基金代码示例.md` 文件
3. 点击"分析"按钮
4. 查看系统给出的建议和分析结果

### 投资风格配置

1. 在首页选择"投资风格配置"
2. 选择预设配置或点击"自定义配置"
3. 设置各类资产比例
4. 保存配置方案

## 注意事项

1. **功能独立性**：买入/卖出时机建议和投资风格配置是两个完全独立的功能，互不影响
2. **数据来源**：系统使用东方财富基金API获取数据，数据仅供参考，不构成投资建议
3. **技术分析局限性**：系统基于技术指标分析，市场有风险，投资需谨慎
4. **数据真实性**：
   - 系统优先使用真实API数据
   - 如果无法获取真实数据，会使用模拟数据并显示警告提示
   - 如果发现数据与官方平台不一致，请查看 `数据源说明.md`
   - 实际投资请以官方平台数据为准
5. **缓存机制**：系统使用本地缓存机制，数据缓存时间为5分钟，可在`config.py`中调整
6. **API限制**：某些基金代码可能无法通过API获取，或存在访问频率限制

## 项目结构

```
economy/
├── README.md                 # 项目说明文档
├── app.py                    # Flask主应用
├── config.py                 # 配置文件
├── requirements.txt          # Python依赖（pip方式）
├── environment.yml           # Conda环境配置（推荐）
├── setup.bat                 # Windows快速安装脚本
├── setup.sh                  # Linux/Mac快速安装脚本
├── data_fetcher.py          # 数据获取模块
├── indicators.py             # 技术指标计算
├── trend_analyzer.py         # 趋势分析
├── timing_advisor.py         # 买入卖出建议
├── risk_profiles.py          # 风险偏好配置
├── utils.py                  # 工具函数
├── templates/
│   └── index.html           # 主页面
└── static/
    ├── css/
    │   └── style.css        # 样式文件
    └── js/
        └── main.js          # 前端交互逻辑
```

## 开发说明

本项目采用模块化设计，各功能模块独立，便于维护和扩展。

- `data_fetcher.py`：负责从API获取基金数据，包含缓存机制
- `indicators.py`：计算各类技术指标
- `trend_analyzer.py`：分析趋势和支撑阻力位
- `timing_advisor.py`：综合分析和生成买入卖出建议
- `risk_profiles.py`：管理投资风格配置

## API返回数据结构

系统使用的东方财富基金API返回的完整数据结构包含以下信息：

### 主要字段
- **单位净值（DWJZ）**：基金的单位净值
- **累计净值（LJJZ）**：包含历史分红的累计净值
- **日增长率（JZZZL）**：当日的涨跌幅百分比
- **申购状态（SGZT）**：开放申购/限制大额申购/暂停申购
- **赎回状态（SHZT）**：开放赎回/暂停赎回
- **基金类型（FundType）**：基金的类型（如混合型、股票型等）

详细说明请参考 `API返回数据结构说明.md` 文件。

## 基金信息展示

系统现在支持全面的基金信息展示：

### 基本信息
- 基金代码、名称（从网页自动提取真实名称）
- 基金类型（从API获取，自动将代码转换为中文名称，如"002"→"混合型"）
- 单位净值、累计净值
- 更新日期

### 交易状态
- 申购状态（用颜色标识：开放-绿色、限制-黄色、暂停-红色）
- 赎回状态（用颜色标识：开放-绿色、暂停-红色）

### 历史数据表格
- 日期、单位净值、累计净值
- 涨跌幅（带颜色标识）
- 申购状态、赎回状态

## 更新日志

- v1.2.0：改进基金名称和类型显示
  - 基金名称：使用多种方法从网页提取真实名称（不再显示"基金018409"）
  - 基金类型：自动将代码转换为中文名称（"002"→"混合型"）
  - 详细说明请参考 `基金名称和类型获取说明.md`
- v1.1.0：增强基金信息展示，支持累计净值、交易状态等完整信息
- v1.0.0：初始版本，实现买入/卖出时机分析和投资风格配置管理

