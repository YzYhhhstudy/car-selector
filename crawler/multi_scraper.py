"""
多源汽车数据爬虫
支持: 懂车帝、汽车之家、易车
"""
import requests
from bs4 import BeautifulSoup
import json
import time
import random
import re
from concurrent.futures import ThreadPoolExecutor
from fake_useragent import UserAgent
from config import CONFIG, TAXI_KEYWORDS, REQUEST_CONFIG

class MultiCarScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.cars = {}  # 用dict去重
    
    def get_headers(self, referer=""):
        return {
            "User-Agent": self.ua.random,
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Referer": referer or "https://www.dongchedi.com/",
        }
    
    def delay(self):
        time.sleep(random.uniform(*REQUEST_CONFIG["delay"]))
    
    def is_taxi_model(self, name):
        return any(kw in name for kw in TAXI_KEYWORDS)
    
    def get_car_type(self, fuel_text):
        if not fuel_text:
            return "unknown"
        fuel_text = str(fuel_text).lower()
        if any(x in fuel_text for x in ["纯电", "电动", "ev"]):
            return "ev"
        if any(x in fuel_text for x in ["插电", "混动", "phev", "增程", "dmi", "dm-i"]):
            return "hybrid"
        return "fuel"
    
    def filter_car(self, car):
        """筛选符合条件的车"""
        t = car.get("type", "")
        
        # 排除纯电
        if t == "ev":
            return False
        
        price = car.get("price", 0)
        fuel = car.get("fuel_consumption")
        
        # 价格筛选
        if t == "hybrid" and price > CONFIG["hybrid_max_price"]:
            return False
        if t == "fuel" and price > CONFIG["fuel_max_price"]:
            return False
        
        # 油耗筛选
        if fuel:
            if t == "hybrid" and fuel > CONFIG["hybrid_max_fuel"]:
                return False
            if t == "fuel" and fuel > CONFIG["fuel_max_fuel"]:
                return False
        
        return True
    
    def add_car(self, car):
        """添加车型（去重）"""
        key = car.get("name", "").strip()
        if key and self.filter_car(car):
            if key not in self.cars:
                self.cars[key] = car
                print(f"  ✓ {key} ({car.get('type')}) ¥{car.get('price', 0)/10000:.1f}万")
    
    # ========== 懂车帝 ==========
    def scrape_dongchedi(self):
        print("\n[懂车帝] 开始爬取...")
        
        base_url = "https://www.dongchedi.com/motor/pc/car/rank_data"
        
        # 分别爬取不同价格区间
        price_ranges = ["0-7", "7-10"]
        
        for price_range in price_ranges:
            params = {
                "aid": "1839",
                "app_name": "auto_web_pc",
                "city_name": "广州",
                "count": 100,
                "offset": 0,
                "rank_data_type": "11",
                "price": price_range,
                "series_type": "1",  # 轿车
            }
            
            try:
                self.delay()
                resp = self.session.get(base_url, params=params, 
                    headers=self.get_headers("https://www.dongchedi.com/ranking"),
                    timeout=10)
                data = resp.json()
                
                if data.get("status") == 0:
                    items = data.get("data", {}).get("list", [])
                    print(f"  获取到 {len(items)} 款车型 (价格区间: {price_range}万)")
                    
                    for item in items:
                        fuel_form = item.get("fuel_form", "")
                        car_type = self.get_car_type(fuel_form)
                        
                        car = {
                            "name": item.get("series_name", ""),
                            "brand": item.get("brand_name", ""),
                            "type": car_type,
                            "price": item.get("min_price", 0) * 10000,
                            "fuel_consumption": None,
                            "torsion_stiffness": None,
                            "is_taxi": self.is_taxi_model(item.get("series_name", "")),
                            "notes": fuel_form,
                            "source": "dongchedi"
                        }
                        self.add_car(car)
                        
            except Exception as e:
                print(f"  懂车帝爬取失败: {e}")
    
    # ========== 汽车之家 ==========
    def scrape_autohome(self):
        print("\n[汽车之家] 开始爬取...")
        
        # 5-10万轿车列表页
        urls = [
            "https://www.autohome.com.cn/car/0_0-0_0-0_0-0_0-0_0-0_0-5_7-0_0-0_0-0_0-0_0-0-0-0-1-0-0-0-0-0-0-0.html",
            "https://www.autohome.com.cn/car/0_0-0_0-0_0-0_0-0_0-0_0-7_10-0_0-0_0-0_0-0_0-0-0-0-1-0-0-0-0-0-0-0.html",
        ]
        
        for url in urls:
            try:
                self.delay()
                resp = self.session.get(url, 
                    headers=self.get_headers("https://www.autohome.com.cn/"),
                    timeout=10)
                resp.encoding = 'gb2312'
                
                soup = BeautifulSoup(resp.text, 'lxml')
                items = soup.select('.list-cont-main')
                print(f"  获取到 {len(items)} 款车型")
                
                for item in items:
                    try:
                        name_el = item.select_one('.main-title a')
                        price_el = item.select_one('.main-lever-price')
                        
                        if not name_el:
                            continue
                        
                        name = name_el.get_text(strip=True)
                        price_text = price_el.get_text(strip=True) if price_el else ""
                        
                        # 解析价格
                        price_match = re.search(r'(\d+\.?\d*)', price_text)
                        price = float(price_match.group(1)) * 10000 if price_match else 0
                        
                        # 判断类型（从名称推断）
                        car_type = "fuel"
                        if any(x in name.lower() for x in ["dm-i", "dmi", "混动", "phev", "hi·p"]):
                            car_type = "hybrid"
                        elif any(x in name.lower() for x in ["ev", "纯电", "电动"]):
                            car_type = "ev"
                        
                        car = {
                            "name": name,
                            "brand": name.split()[0] if name else "",
                            "type": car_type,
                            "price": price,
                            "fuel_consumption": None,
                            "torsion_stiffness": None,
                            "is_taxi": self.is_taxi_model(name),
                            "notes": "",
                            "source": "autohome"
                        }
                        self.add_car(car)
                        
                    except Exception as e:
                        continue
                        
            except Exception as e:
                print(f"  汽车之家爬取失败: {e}")
    
    # ========== 易车 ==========
    def scrape_yiche(self):
        print("\n[易车] 开始爬取...")
        
        api_url = "https://car.yiche.com/api/car/getSeriesList"
        
        params = {
            "minPrice": 5,
            "maxPrice": 10,
            "bodyType": 1,  # 轿车
            "pageIndex": 1,
            "pageSize": 50,
        }
        
        try:
            self.delay()
            resp = self.session.get(api_url, params=params,
                headers=self.get_headers("https://car.yiche.com/"),
                timeout=10)
            data = resp.json()
            
            items = data.get("data", {}).get("list", [])
            print(f"  获取到 {len(items)} 款车型")
            
            for item in items:
                fuel_type = item.get("fuelType", "")
                car_type = self.get_car_type(fuel_type)
                
                car = {
                    "name": item.get("seriesName", ""),
                    "brand": item.get("brandName", ""),
                    "type": car_type,
                    "price": item.get("minPrice", 0) * 10000,
                    "fuel_consumption": item.get("fuelConsumption"),
                    "torsion_stiffness": None,
                    "is_taxi": self.is_taxi_model(item.get("seriesName", "")),
                    "notes": fuel_type,
                    "source": "yiche"
                }
                self.add_car(car)
                
        except Exception as e:
            print(f"  易车爬取失败: {e}")
    
    def export_js(self, filename="../data.js"):
        """导出为JS文件"""
        cars_list = list(self.cars.values())
        
        # 排序：的士车型优先，然后按价格
        cars_list.sort(key=lambda x: (not x.get("is_taxi", False), x.get("price", 0)))
        
        js_data = []
        for car in cars_list:
            js_data.append({
                "name": car.get("name", ""),
                "brand": car.get("brand", ""),
                "type": car.get("type", "fuel"),
                "price": int(car.get("price", 0)),
                "fuelConsumption": car.get("fuel_consumption"),
                "torsionStiffness": car.get("torsion_stiffness"),
                "isTaxi": car.get("is_taxi", False),
                "license": "C1",
                "notes": car.get("notes", "")
            })
        
        content = f"""// 车型数据库 - 自动生成
// 更新时间: {time.strftime('%Y-%m-%d %H:%M:%S')}
// 数据来源: 懂车帝/汽车之家/易车
const carDatabase = {json.dumps(js_data, ensure_ascii=False, indent=2)};
"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"\n✓ 已导出 {len(js_data)} 款车型到 {filename}")
    
    def run(self):
        print("=" * 50)
        print("多源汽车数据爬虫")
        print("=" * 50)
        print(f"筛选条件:")
        print(f"  混动: ≤{CONFIG['hybrid_max_price']/10000}万, 油耗≤{CONFIG['hybrid_max_fuel']}L")
        print(f"  纯油: ≤{CONFIG['fuel_max_price']/10000}万, 油耗≤{CONFIG['fuel_max_fuel']}L")
        print(f"  排除纯电: {CONFIG['exclude_ev']}")
        
        # 并行爬取
        self.scrape_dongchedi()
        self.scrape_autohome()
        self.scrape_yiche()
        
        print(f"\n共获取 {len(self.cars)} 款符合条件的车型")
        self.export_js()
        
        return list(self.cars.values())


if __name__ == "__main__":
    scraper = MultiCarScraper()
    scraper.run()
