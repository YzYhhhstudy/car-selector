@echo off
echo 安装依赖...
pip install -r requirements.txt

echo.
echo 运行爬虫...
python scraper.py

echo.
echo 完成！数据已导出到 data.js
pause
