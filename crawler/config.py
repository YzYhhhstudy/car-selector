# 筛选配置
CONFIG = {
    # 价格限制（元）
    "hybrid_max_price": 100000,  # 混动落地价上限
    "fuel_max_price": 70000,     # 纯油落地价上限
    
    # 油耗限制（L/100km）
    "hybrid_max_fuel": 4.8,      # 混动亏电油耗上限
    "fuel_max_fuel": 6.0,        # 纯油高速油耗上限
    
    # 抗扭刚度（kN·m/°）
    "min_torsion": 35,
    
    # 准驾车型
    "license": "C1",
    
    # 排除纯电
    "exclude_ev": True,
}

# 的士常用车型关键词
TAXI_KEYWORDS = [
    "秦", "帝豪", "逸动", "艾瑞泽", "捷达", "桑塔纳", "朗逸",
    "轩逸", "卡罗拉", "雷凌", "启源", "驱逐舰", "风云"
]

# 汽车之家分类URL
AUTOHOME_URLS = {
    # 5-10万轿车
    "sedan_5_10": "https://www.autohome.com.cn/car/0_0-0_0-0_0-0_0-0_0-0_0-5_10-0_0-0_0-0_0-0_0-0-0-0-1-0-0-0-0-0-0-0.html",
    # 5-7万轿车
    "sedan_5_7": "https://www.autohome.com.cn/car/0_0-0_0-0_0-0_0-0_0-0_0-5_7-0_0-0_0-0_0-0_0-0-0-0-1-0-0-0-0-0-0-0.html",
}

# 请求配置
REQUEST_CONFIG = {
    "timeout": 10,
    "retry": 3,
    "delay": (1, 3),  # 随机延迟范围（秒）
}
