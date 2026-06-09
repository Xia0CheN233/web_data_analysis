#-*- codeing = utf-8 -*-
#@Time : 2026/6/9
#@Author : lzz
#@File : testCloud.py
#@Software: PyCharm
#@Desc: 生成Bilibili热门视频词云图片（含停用词过滤）

import jieba                            # 分词
from matplotlib import pyplot as plt    # 绘图，数据可视化
from wordcloud import WordCloud         # 词云
from PIL import Image                   # 图片处理
import numpy as np                      # 矩阵运算
import sqlite3                          # 数据库


# 中文停用词表
STOP_WORDS = set([
    # 代词
    "我", "你", "他", "她", "它", "我们", "你们", "他们", "她们", "它们",
    "自己", "人家", "别人", "大家", "谁", "什么", "哪", "哪儿", "哪里",
    "怎么", "怎么样", "如何", "为什么", "多少", "几", "这", "那", "这个",
    "那个", "这些", "那些", "这里", "那里", "这边", "那边", "这样", "那样",
    # 助词/虚词
    "的", "了", "在", "是", "和", "与", "及", "或", "也", "就", "都",
    "而", "但", "被", "把", "从", "对", "为", "以", "到", "上", "中",
    "下", "不", "很", "会", "能", "要", "有", "着", "等", "个", "所",
    "又", "去", "来", "让", "给", "向", "往", "还", "只", "并", "却",
    "已", "将", "可", "啊", "吧", "吗", "呢", "嘛", "哦", "噢", "哈",
    "呀", "哇", "呵", "嘿", "嗯", "哎", "喂", "啦", "哟", "噢",
    # 连词/介词
    "因为", "所以", "如果", "虽然", "但是", "然而", "而且", "然后",
    "于是", "不过", "只是", "还是", "或者", "以及", "甚至", "关于",
    "对于", "按照", "根据", "经过", "通过", "由于", "为了",
    # 常见无意义词
    "就是", "一个", "没有", "已经", "还是", "不是", "可以", "出来",
    "起来", "时候", "知道", "觉得", "什么", "一样", "这样", "那样",
    "真的", "其实", "现在", "如果", "可能", "应该", "比较", "需要",
    "看到", "看过", "看到", "发生", "进行", "开始", "因为", "所以",
    "成为", "作为", "然后", "第一", "第二", "第三",
    # 单个字（过滤所有单字）
    "一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
    "百", "千", "万", "亿", "年", "月", "日", "时", "分", "秒",
    "做", "看", "说", "想", "用", "新", "大", "小", "好", "多",
    "少", "全", "最", "更", "每", "各", "某", "之", "其",
    # B站特定无意义词
    "视频", "哔哩哔哩", "bilibili", "B站", "b站", "UP", "up",
])


def filter_stop_words(text):
    """对文本进行分词并过滤停用词"""
    words = jieba.cut(text)
    filtered = []
    for word in words:
        word = word.strip()
        # 过滤：空字符串、单字（除英文外）、停用词、纯数字、纯标点
        if not word:
            continue
        if word in STOP_WORDS:
            continue
        if len(word) <= 1 and not word.isascii():
            continue
        if word.isdigit():
            continue
        filtered.append(word)
    return ' '.join(filtered)


# ===== 生成标题词云 =====
con = sqlite3.connect('bilibili.db')
cur = con.cursor()
sql = 'select title from bilibili_hot'
data = cur.execute(sql)
title_text = ""
for item in data:
    title_text = title_text + item[0] + " "
cur.close()
con.close()

title_string = filter_stop_words(title_text)

img = Image.open(r'.\static\assets\img\tree.jpg')
img_array = np.array(img)

wc = WordCloud(
    background_color='white',
    mask=img_array,
    font_path="msyh.ttc",
    max_words=200,
    max_font_size=100,
    random_state=42,
    stopwords=STOP_WORDS,
)
wc.generate_from_text(title_string)

fig = plt.figure(1, figsize=(10, 8))
plt.imshow(wc)
plt.axis('off')
plt.savefig(r'.\static\assets\img\title_cloud.jpg', dpi=500, bbox_inches='tight')
plt.close()
print("标题词云已保存: static/assets/img/title_cloud.jpg")

# ===== 生成分区/描述词云 =====
con2 = sqlite3.connect('bilibili.db')
cur2 = con2.cursor()
sql2 = 'select category, description from bilibili_hot'
data2 = cur2.execute(sql2)
desc_text = ""
for item in data2:
    desc_text = desc_text + item[0] + " " + (item[1] if item[1] else "") + " "
cur2.close()
con2.close()

desc_string = filter_stop_words(desc_text)

wc2 = WordCloud(
    background_color='white',
    mask=img_array,
    font_path="msyh.ttc",
    max_words=150,
    max_font_size=80,
    random_state=42,
    stopwords=STOP_WORDS,
)
wc2.generate_from_text(desc_string)

fig2 = plt.figure(2, figsize=(10, 8))
plt.imshow(wc2)
plt.axis('off')
plt.savefig(r'.\static\assets\img\category.jpg', dpi=500, bbox_inches='tight')
plt.close()
print("分区词云已保存: static/assets/img/category.jpg")

print("所有词云生成完毕！")
