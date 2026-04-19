import pymysql
import requests
import json

url = "https://data.moenv.gov.tw/api/v2/aqx_p_02?api_key=af57253c-e838-46da-a1f5-12b43afd75f3&limit=1000&sort=datacreationdate%20desc&format=JSON"


table_str = """
create table if not exists pm25(
    id int auto_increment primary key,
    site varchar(25),
    county varchar(25),
    pm25 int,
    datacreationdate datetime,
    itemunit varchar(20),
    unique key site_time (site, datacreationdate)
)
"""
sqlstr = """insert ignore into pm25(site,county,pm25,datacreationdate,itemunit)
 values(%s,%s,%s,%s,%s)"""

conn, cursor = None, None


def open_db():
    global conn, cursor
    try:
        conn = pymysql.connect(
            user="root",
            db="demo1",
            port=3307,
            password="",
            host="localhost",
        )
        print("資料庫開啟成功!")
        cursor = conn.cursor()
        cursor.execute(table_str)
        conn.commit()
    except Exception as e:
        print(e)


def close_db():
    if conn is not None:
        conn.close()
        print("資料庫關閉成功!")


def get_open_data():
    res = requests.get(url, verify=False)
    datas = [list(i.values()) for i in res.json() if list(i.values())[2] != ""]
    return datas


def write_to_db():
    try:
        datas = get_open_data()
        if len(datas) == 0:
            print("目前無資料")
            return
        size = cursor.executemany(sqlstr, datas)
        conn.commit()
        print(f"寫入{size}筆資料成功!")
        return size
    except Exception as e:
        print(e)


open_db()
write_to_db()
close_db()
