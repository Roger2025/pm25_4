import pymysql
import requests
import json

url = "https://data.moenv.gov.tw/api/v2/aqx_p_02?api_key=846e44e1-8cc5-4893-ad87-c79d2d383706&limit=1000&sort=datacreationdate%20desc&format=JSON"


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
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    # print(f"API 狀態碼: {res.status_code}")
    # print(f"內容前 50 字: '{res.text[:50]}'")
    res = requests.get(url, headers=headers, verify=False)
    print(res)
    datas = [list(i.values()) for i in res.json() if list(i.values())[2] != ""]
    return datas


def write_to_sql():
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
    return 0


# 開啟,寫入,關閉(功能函式整合)
def open_db_write_close():
    try:
        open_db()
        size = write_to_sql()
        return {"結果": "success", "寫入比數": size}
    except Exception as e:
        print(e)
        return {"結果": "錯誤"}
    finally:
        close_db()


def get_max_data_to_sql():
    try:
        open_db()
        sqlstr = """
            select site,county,pm25,datacreationdate,itemunit from pm25
            where datacreationdate=(select max(datacreationdate) from pm25)
        """
        cursor.execute(sqlstr)
        datas = cursor.fetchall()
        return datas
    except Exception as e:
        print(e)
    finally:
        close_db()
    return None


def get_avg_to_sql():
    try:
        open_db()
        sqlstr = """
        select county,round(avg(pm25),2) from pm25 group by county
        """
        cursor.execute(sqlstr)
        datas = cursor.fetchall()
        return datas
    except Exception as e:
        print(e)
    finally:
        close_db()
    return None


# open_db()
# write_to_sql()
# close_db()
open_db_write_close()
# print(get_max_data_to_sql())
