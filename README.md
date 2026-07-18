# BaiduJobSpider - 百度招聘岗位多线程去重爬虫

## 项目介绍
针对百度人才招聘官网（talent.baidu.com）开发的岗位数据采集爬虫，用于批量抓取 Python 相关社招岗位信息。
该网站存在前端 JS 防调试反爬机制，直接打开开发者工具会触发页面白屏拦截，本项目通过 Chrome 脚本断点逆向绕过前端校验，成功捕获后端数据接口，并基于多线程、Redis 去重、MySQL 连接池实现高效、稳定的数据采集与持久化存储。

> 本项目仅用于 Python 爬虫技术学习与交流，请勿用于商业用途与恶意爬取，请遵守网站 `robots.txt` 协议与相关法律法规。

## 技术栈
- **编程语言**：Python 3.x
- **网络请求**：requests
- **并发处理**：concurrent.futures.ThreadPoolExecutor
- **数据存储**：MySQL + pymysql + DBUtils（连接池）
- **数据去重**：Redis + hashlib（MD5 数据指纹）
- **逆向调试**：Chrome DevTools 脚本断点调试

## 核心特性
1. **JS 反爬绕过**：破解前端防调试白屏拦截，成功抓取后端 POST 数据接口
2. **多线程并发**：线程池实现分页并行采集，大幅提升爬取效率
3. **连接池优化**：基于 DBUtils 构建 MySQL 连接池，减少连接创建销毁开销
4. **数据去重**：MD5 数据指纹 + Redis Set 集合，实现毫秒级重复数据过滤
5. **工程化容错**：自动建表、SQL 事务回滚、异常捕获，保证数据写入稳定

## 反爬绕过方案
**反爬特征**：直接打开页面并开启开发者工具时，页面会立即白屏，无法查看接口与页面源码。

**绕过步骤**：
1. 新开无痕浏览器窗口，访问目标招聘页面
2. 打开开发者工具 → 「Sources」面板，开启脚本断点
3. 搜索空白页拦截 URL，定位到前端拦截逻辑的 JS 文件
4. 在断点处注释掉页面屏蔽相关代码，放行 JS 执行
5. 页面正常渲染后，在 Network 面板捕获岗位列表 POST 接口，提取请求头与请求参数

## 环境依赖
- Python 3.8+
- MySQL 5.7+ / 8.0+
- Redis 5.0+

安装第三方依赖：
```bash
pip install requests pymysql DBUtils redis

## 快速开始

1. **克隆项目**
```bash
git clone https://github.com/feng25927/BaiduJobSpider.git
cd BaiduJobSpider


2.注意事项
  本项目仅作技术学习使用，请勿高频、大规模爬取目标网站，避免对服务器造成压力
  网站接口与反爬策略可能更新，若接口失效需重新抓包调试
  运行前请确保本地 MySQL 与 Redis 服务正常启动
