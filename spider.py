# -*-coding=utf-8 #-*-
# @Time :2026/6/9
# @Author:lzz
# @File:spider.py
# @Desc: 爬取Bilibili热门排行榜数据

import requests
import xlwt
import sqlite3
import time


def main():
    baseurl = "https://api.bilibili.com/x/web-interface/popular"
    datalist = getData(baseurl)
    savepath = "Bilibili热门视频.xls"
    dbpath = "bilibili.db"
    # 保存数据
    saveData(datalist, savepath)
    saveData2DB(datalist, dbpath)
    print("爬取完毕！共获取%d条视频数据" % len(datalist))


# Bilibili API请求头
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://www.bilibili.com/",
    "Origin": "https://www.bilibili.com",
}


# 请求API获取JSON数据
def askURL(url, params=None):
    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get("code") != 0:
            print("API返回错误: %s" % data.get("message", "未知错误"))
            return None
        return data.get("data")
    except requests.exceptions.RequestException as e:
        print("请求失败: %s" % str(e))
        return None


# 爬取数据
# 格式化时长（秒）
def format_duration(seconds):
    if seconds < 60:
        return "00:%02d" % seconds
    elif seconds < 3600:
        return "%02d:%02d" % (seconds // 60, seconds % 60)
    else:
        h = seconds // 3600
        m = (seconds % 3600) // 60
        s = seconds % 60
        return "%d:%02d:%02d" % (h, m, s)


def getData(baseurl):
    datalist = []

    for page in range(1, 3):  # 第1页和第2页，每页50条，共100条
        print("正在爬取第%d页..." % page)
        data = askURL(baseurl, params={"pn": page, "ps": 50})

        if data is None:
            print("第%d页爬取失败，跳过" % page)
            continue

        video_list = data.get("list", [])
        if not video_list:
            print("第%d页没有数据" % page)
            break

        for video in video_list:
            try:
                item = []

                aid = video.get("aid", 0)
                item.append(str(aid))

                bvid = video.get("bvid", "")
                item.append(bvid)

                title = video.get("title", "").replace("\n", " ").replace("\r", " ")
                item.append(title)

                pic = video.get("pic", "")
                item.append(pic)

                duration = video.get("duration", 0)
                item.append(format_duration(duration))

                # 作者信息
                owner = video.get("owner", {})
                author_name = owner.get("name", "")
                item.append(author_name)
                author_mid = str(owner.get("mid", 0))
                item.append(author_mid)

                # 统计信息
                stat = video.get("stat", {})
                view_count = stat.get("view", 0)
                item.append(str(view_count))
                danmaku_count = stat.get("danmaku", 0)
                item.append(str(danmaku_count))
                reply_count = stat.get("reply", 0)
                item.append(str(reply_count))
                favorite_count = stat.get("favorite", 0)
                item.append(str(favorite_count))
                coin_count = stat.get("coin", 0)
                item.append(str(coin_count))
                share_count = stat.get("share", 0)
                item.append(str(share_count))
                like_count = stat.get("like", 0)
                item.append(str(like_count))

                # 分区信息
                category = video.get("tname", "")
                item.append(category)

                # 发布时间
                pubdate = video.get("pubdate", 0)
                item.append(str(pubdate))

                # 视频简介
                desc = video.get("desc", "").replace("\n", " ").replace("\r", " ")
                item.append(desc)

                datalist.append(item)

            except Exception as e:
                print("解析视频数据时出错: %s" % str(e))
                continue

        time.sleep(0.5)  # 礼貌延迟，避免请求过快

    return datalist


# 保存数据到Excel
def saveData(datalist, savepath):
    print("正在保存到Excel...")
    book = xlwt.Workbook(encoding="utf-8")
    sheet = book.add_sheet('Bilibili热门视频', cell_overwrite_ok=True)

    col = ("视频aid", "视频bvid", "标题", "封面链接", "时长", "UP主", "UP主mid",
           "播放量", "弹幕数", "评论数", "收藏数", "投币数", "分享数", "点赞数",
           "分区", "发布时间戳", "简介")
    for i in range(0, len(col)):
        sheet.write(0, i, col[i])

    for i in range(0, len(datalist)):
        data = datalist[i]
        for j in range(0, len(col)):
            sheet.write(i + 1, j, data[j])

    book.save(savepath)
    print("Excel保存完成: %s" % savepath)


# 保存数据到SQLite数据库
def saveData2DB(datalist, dbpath):
    print("正在保存到数据库...")
    init_db(dbpath)
    conn = sqlite3.connect(dbpath)
    cur = conn.cursor()

    for data in datalist:
        for index in range(len(data)):
            data[index] = '"' + str(data[index]).replace('"', '""') + '"'
        sql = '''
            insert into bilibili_hot(
                aid, bvid, title, pic, duration, author_name, author_mid,
                view_count, danmaku_count, reply_count, favorite_count,
                coin_count, share_count, like_count, category, pubdate, description
            ) values(%s)''' % ",".join(data)
        try:
            cur.execute(sql)
            conn.commit()
        except Exception as e:
            print("插入数据失败: %s" % str(e))
            continue

    cur.close()
    conn.close()
    print("数据库保存完成: %s" % dbpath)


# 初始化数据库表
def init_db(dbpath):
    conn = sqlite3.connect(dbpath)
    cursor = conn.cursor()

    sql = '''
        create table if not exists bilibili_hot
        (
        id integer primary key autoincrement,
        aid integer,
        bvid text,
        title text,
        pic text,
        duration text,
        author_name text,
        author_mid text,
        view_count integer,
        danmaku_count integer,
        reply_count integer,
        favorite_count integer,
        coin_count integer,
        share_count integer,
        like_count integer,
        category text,
        pubdate integer,
        description text
        )
    '''
    cursor.execute(sql)
    conn.commit()
    conn.close()
    print("数据库表初始化完成")


if __name__ == "__main__":
    main()
