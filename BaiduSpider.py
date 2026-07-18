import pymysql
import requests
import hashlib
import redis
from dbutils.pooled_db import  PooledDB
from concurrent.futures import ThreadPoolExecutor,as_completed
class BaiduWorkSpider:
    redis_client = redis.Redis()
    def __init__(self):
        self.pool = PooledDB(
            creator=pymysql,
            maxconnections=10,
            host='127.0.0.1',
            port=3306,
            user='root',
            password='your_password',
            database='py_spider',
            charset='utf8'
        )
        self.url = 'https://talent.baidu.com/httservice/getPostListNew'
        self.headers = {
            "Referer": "https://talent.baidu.com/jobs/social-list?search=python",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36"
        }
    def get_work_info(self,page):
        print(f"正在爬取第{page}页数据")
        data = {
            'recruitType': 'SOCIAL',
            'pageSize': '10',
            'keyWord': 'python',
            'curPage': page,
            'projectType': '',
        }
        response = requests.post(url=self.url,headers=self.headers,data=data).json()
        return response

    def parse_data_work(self,response):

        for item in response['data']['list']:
            result = dict()
            result['postType'] = item['postType']
            result['company_palce'] = item['workPlace']
            result['city'] = item['serviceCondition']
            self.save_data_work(result)

    @staticmethod
    def md5_data(dict_item):
        """
        对数据进行md5加密
        :param dict_item:
        :return:
        """
        # print(dict_item)
        md5 = hashlib.md5()
        md5.update(str(dict_item).encode('utf-8'))
        return md5.hexdigest()
    def save_data_work(self,result):

        #创建数据库连接池
        with self.pool.connection() as conn:
            #创建连接池游标对象
            with conn.cursor() as cursor:
                redis_data = self.md5_data(result)
                # 判断数据是否重复,重复返回0，成功返回1
                result_num = self.redis_client.sadd('baidu:filter',redis_data)
                if result_num:

                    sql = 'insert into baidu_work(postType,city,company_palce) values(%s,%s,%s)'
                    try:
                        cursor.execute(sql,result)
                        conn.commit()
                        print("数据插入成功！！！")
                    except Exception as e:
                        print(f"插入数据失败：原因：{e}")
                        conn.rollback()
                else:
                   pass
    def create_table(self):
        with self.pool.connection() as conn:
            with conn.cursor() as cursor:
                create_table_sql = """
                    create table if not exists baidu_work(
                        id int primary key auto_increment,
                        postType varchar(100),
                        city varchar(100),
                        company_palce text
                    );
                """
                try:
                    cursor.execute(create_table_sql)
                    print("创建表成功！！！")
                except Exception as e:
                    print(f"创建表失败：原因：{e}")
    def mian(self):
        self.create_table()
        end_page = int(input("请输入要的页码数量"))
        with ThreadPoolExecutor(max_workers=10) as pool:
            future_list = [pool.submit(self.get_work_info,page) for page in range(1,end_page+1)]
            for future in as_completed(future_list):
                response = future.result()
                self.parse_data_work(response)
        print()
if __name__ == '__main__':
    baidu = BaiduWorkSpider()
    baidu.mian()









