from flask import Flask, render_template
import sqlite3
import time

app = Flask(__name__)


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/index')
def home():
    return index()


@app.route('/movie')
def movie():
    datalist = []
    con = sqlite3.connect("bilibili.db")
    cur = con.cursor()
    sql = """select id, aid, bvid, title, pic, duration, author_name, author_mid,
                    view_count, danmaku_count, reply_count, favorite_count,
                    coin_count, share_count, like_count, category,
                    datetime(pubdate, 'unixepoch', 'localtime') as pubdate_formatted,
                    description
             from bilibili_hot order by view_count desc"""
    data = cur.execute(sql)
    for item in data:
        datalist.append(item)
    cur.close()
    con.close()
    return render_template("movie.html", videos=datalist)


@app.route('/score')
def score():
    # Chart 1: 分区分布 (category distribution)
    categories = []
    category_counts = []
    con = sqlite3.connect("bilibili.db")
    cur = con.cursor()
    sql = "select category, count(category) from bilibili_hot group by category order by count(category) desc"
    data = cur.execute(sql)
    for item in data:
        categories.append(str(item[0]))
        category_counts.append(item[1])

    # Chart 2: Top 10 播放量最高的视频
    top_titles = []
    top_views = []
    sql2 = "select title, view_count from bilibili_hot order by view_count desc limit 10"
    data2 = cur.execute(sql2)
    for item2 in data2:
        # 截断过长的标题
        title = str(item2[0])
        if len(title) > 15:
            title = title[:15] + "..."
        top_titles.append(title)
        top_views.append(item2[1])

    # Chart 3: 互动数据概览 (engagement overview)
    engagement_labels = ["点赞", "投币", "收藏", "分享", "弹幕"]
    engagement_data = []
    sql3 = """select
        sum(like_count) as total_likes,
        sum(coin_count) as total_coins,
        sum(favorite_count) as total_favorites,
        sum(share_count) as total_shares,
        sum(danmaku_count) as total_danmaku
        from bilibili_hot"""
    data3 = cur.execute(sql3)
    row = data3.fetchone()
    if row:
        engagement_data = [row[0], row[1], row[2], row[3], row[4]]

    cur.close()
    con.close()

    return render_template("score.html",
                           categories=categories,
                           category_counts=category_counts,
                           top_titles=top_titles,
                           top_views=top_views,
                           engagement_labels=engagement_labels,
                           engagement_data=engagement_data)


@app.route('/word')
def word():
    return render_template("cloud.html")


@app.route('/team')
def team():
    return render_template("team.html")


if __name__ == '__main__':
    app.run()
