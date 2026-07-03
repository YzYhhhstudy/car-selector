"""
汽车数据爬虫 - 抓取汽车之家数据
"""
import requests
from bs4 import BeautifulSoup
import json
import time
import random
import re
from fake_useragent import UserAgent
from config import CONFIG, TAXI_KEYWORDS, REQUEST_CONFIG

class CarScraper:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.cars = []
    
    def get_headers(self):
        return {
            "User-Agent": self.ua.random,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Referer": "https://www.autohome.com.cn/",
        }
    
    def random_delay(self):
        delay = random.uniform(*REQUEST_CONFIG["delay"])
        time.sleep(delay)
    
    def fetch_page(self, url):
        """获取页面内容"""
        for i in range(REQUEST_CONFIG["retry"]):
            try:
                self.random_delay()
                resp = self.session.get(
                    url, 
                    headers=self.get_headers(),
                    timeout=REQUEST_CONFIG["timeout"]
                )
                resp.encoding = 'gb2312'
                return resp.text
            except Exception as e:
                print(f"请求失败 ({i+1}/{REQUEST_CONFIG['retry']}): {e}")
        return None
    
    def parse_car_list(self, html):
        """解析车型列表页"""
        soup = BeautifulSoup(html, 'lxml')
        car_items = soup.select('.list-cont .list-cont-main')
        
        results = []
        for item in car_items:
            try:
                # 车型名称
                name_el = item.select_one('.main-title a')
                if not name_el:
                    continue
                name = name_el.get_text(strip=True)
                car_url = "https:" + name_el.get('href', '')
                
                # 价格区间
                price_el = item.select_one('.main-lever-price')
                price_text = price_el.get_text(strip=True) if price_el else ""
                
                results.append({
                    "name": name,
                    "url": car_url,
                    "price_text": price_text
                })
            except Exception as e:
                print(f"解析车型失败: {e}")
                continue
        
        return results
    
    def parse_car_detail(self, url):
        """解析车型详情页获取配置参数"""
        html = self.fetch_page(url)
        if not html:
            return None
        
        soup = BeautifulSoup(html, 'lxml')
        detail = {}
        
        try:
            # 获取车型配置页URL
            config_url = url.replace('.htm', '/config.htm')
            config_html = self.fetch_page(config_url)
            if config_html:
                config_soup = BeautifulSoup(config_html, 'lxml')
                # 解析配置表格
                detail = self.parse_config_table(config_soup)
        except Exception as e:
            print(f"解析详情失败: {e}")
        
        return detail
    
    def parse_config_table(self, soup):
        """解析配置表格"""
        config = {
            "fuel_type": None,
            "fuel_consumption": None,
            "torsion_stiffness": None,
        }
        
        # 查找燃料类型
        fuel_rows = soup.select('tr')
        for row in fuel_rows:
            text = row.get_text()
            if '燃料类型' in text or '能源类型' in text:
                cells = row.select('td')
                if cells:
                    config["fuel_type"] = cells[0].get_text(strip=True)
            
            if '综合油耗' in text or '工信部油耗' in text:
                cells = row.select('td')
                if cells:
                    fuel_text = cells[0].get_text(strip=True)
                    match = re.search(r'(\d+\.?\d*)', fuel_text)
                    if match:
                        config["fuel_consumption"] = float(match.group(1))
        
        return config
    
    def is_taxi_model(self, name):
        """判断是否为的士常用车型"""
        return any(kw in name for kw in TAXI_KEYWORDS)
    
    def determine_type(self, fuel_type_text):
        """判断动力类型"""
        if not fuel_type_text:
            return "unknown"
        if "纯电" in fuel_type_text or "电动" in fuel_type_text:
            return "ev"
        if "插电" in fuel_type_text or "混动" in fuel_type_text or "增程" in fuel_type_text:
            return "hybrid"
        return "fuel"
    
    def filter_car(self, car):
        """根据配置筛选车型"""
        car_type = car.get("type", "unknown")
        
        # 排除纯电
        if CONFIG["exclude_ev"] and car_type == "ev":
            return False
        
        # 价格筛选
        price = car.get("price", 0)
        if car_type == "hybrid" and price > CONFIG["hybrid_max_price"]:
            return False
        if car_type == "fuel" and price > CONFIG["fuel_max_price"]:
            return False
        
        # 油耗筛选
        fuel = car.get("fuel_consumption")
        if fuel:
            if car_type == "hybrid" and fuel > CONFIG["hybrid_max_fuel"]:
                return False
            if car_type == "fuel" and fuel > CONFIG["fuel_max_fuel"]:
                return False
        
        return True
    
    def scrape_dongchedi(self):
        """爬取懂车帝数据（备用方案）"""
        print("正在爬取懂车帝数据...")
        
        # 懂车帝API接口
        api_url = "https://www.dongchedi.com/motor/pc/car/rank_data"
        params = {
            "aid": "1839",
            "app_name": "auto_web_pc",
            "city_name": "广州",
            "count": 50,
            "offset": 0,
            "month": "",
            "new_energy_type": "",  # 空=全部, 1=纯电, 2=插混, 3=增程
            "rank_data_type": "11",  # 销量榜
            "brand_id": "",
            "price": "5-10",  # 价格区间（万）
            "manufacturer": "",
            "series_type": "",  # 1=轿车
        }
        
        try:
            resp = self.session.get(
                api_url,
                params=params,
                headers=self.get_headers(),
                timeout=REQUEST_CONFIG["timeout"]
            )
            data = resp.json()
            
            if data.get("status") == 0:
                car_list = data.get("data", {}).get("list", [])
                for item in car_list:
                    car = {
                        "name": item.get("series_name", ""),
                        "brand": item.get("brand_name", ""),
                        "price": item.get("min_price", 0) * 10000,
                        "fuel_type": item.get("fuel_type", ""),
                        "source": "dongchedi"
                    }
                    car["type"] = self.determine_type(car["fuel_type"])
                    car["is_taxi"] = self.is_taxi_model(car["name"])
                    
                    if self.filter_car(car):
                        self.cars.append(car)
                        
        except Exception as e:
            print(f"懂车帝爬取失败: {e}")
    
    def export_to_js(self, filename="../data.js"):
        """导出为JS数据文件"""
        js_cars = []
        for car in self.cars:
            js_car = {
                "name": car.get("name", ""),
                "brand": car.get("brand", ""),
                "type": car.get("type", "fuel"),
                "price": car.get("price", 0),
                "fuelConsumption": car.get("fuel_consumption"),
                "torsionStiffness": car.get("torsion_stiffness"),
                "isTaxi": car.get("is_taxi", False),
                "license": "C1",
                "notes": car.get("notes", "")
            }
            js_cars.append(js_car)
        
        js_content = f"""// 车型数据库 - 自动生成于 {time.strftime('%Y-%m-%d %H:%M:%S')}
// 数据来源: 汽车之家/懂车帝
const carDatabase = {json.dumps(js_cars, ensure_ascii=False, indent=4)};
"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(js_content)
        
        print(f"已导出 {len(js_cars)} 款车型到 {filename}")
    
    def run(self):
        """运行爬虫"""
        print("=" * 50)
        print("汽车数据爬虫启动")
        print("=" * 50)
        
        # 爬取懂车帝（API更稳定）
        self.scrape_dongchedi()
        
        print(f"\n共获取 {len(self.cars)} 款符合条件的车型")
        
        # 导出数据
        self.export_to_js()
        
        return self.cars


if __name__ == "__main__":
    scraper = CarScraper()
    scraper.run()
