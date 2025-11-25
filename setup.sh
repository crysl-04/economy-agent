#!/bin/bash
echo "正在创建conda环境..."
conda env create -f environment.yml

if [ $? -ne 0 ]; then
    echo ""
    echo "环境创建失败，尝试手动创建..."
    conda create -n economy python=3.10 -y
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate economy
    echo "正在使用国内镜像源安装依赖包..."
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
else
    echo ""
    echo "环境创建完成！"
fi

echo ""
echo "请使用以下命令激活环境："
echo "conda activate economy"
echo ""
echo "然后运行应用："
echo "python app.py"
echo ""
echo "或者直接运行："
echo "./run.sh"

