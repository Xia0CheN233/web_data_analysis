# 🎬 Python 爬取Bilibili热门排行榜 及数据可视化

基于 Python 编写的爬虫程序，调用Bilibili公开API获取热门排行榜视频数据，并使用 Flask 框架将其搭建为可交互的 Web 数据可视化呈现平台。

## 🛠️ 项目技术栈
- **后端框架**：`Flask`, `Python3`
- **前端技术**：`HTML/CSS/JS`, `Echarts` (用于数据图表展示)
- **数据获取**：`requests` (调用Bilibili API)
- **数据存储**：`SQLite` 数据库
- **其他相关**：`WordCloud` (词云生成), `jieba` (中文分词)

## 📁 目录结构说明

```
.
│  app.py               ----- Flask 框架后端主程序
│  bilibili.db          ----- SQLite 数据库文件（存储爬取后的视频数据）
│  README.md            ----- 项目说明文档
│  requirements.txt     ----- 依赖包环境版本要求
│  spider.py            ----- 爬虫主程序（调用Bilibili API获取热门视频数据）
│  testCloud.py         ----- 词云生成脚本
├─static                ----- 静态资源文件夹 (JS, CSS, 图片等)
├─templates             ----- HTML 页面模板文件夹
└─venv                  ----- Python 虚拟环境 (推荐)
```

## 🚀 快速开始

### 1. 克隆项目或下载源码
将本项目克隆到本地机器：
```
git clone <本项目的云端地址>
cd <项目目录>
```

### 2. 构建虚拟环境并安装依赖
建议使用 Python3 的虚拟环境运行本项目：
```
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate
# 激活虚拟环境 (macOS/Linux)
source venv/bin/activate

# 安装相关依赖
pip install -r requirements.txt
```

### 3. 数据爬取
运行爬虫脚本获取Bilibili热门排行数据：
```
python spider.py
```
爬虫会调用Bilibili热门API，获取100个热门视频的数据，并保存到 `bilibili.db` 数据库和Excel文件中。

### 4. 生成词云（可选）
```
python testCloud.py
```
生成标题词云和分区描述词云图片。

### 5. 启动 Flask Web 服务
运行以下命令启动项目后端：
```
python app.py
```
随后在浏览器中访问: [http://127.0.0.1:5000](http://127.0.0.1:5000/) 即可查看可视化页面。

## 📸 页面展示

- **首页**: 项目概览，展示视频数量、统计图表数量等信息
- **视频列表**: 热门视频Top100详细列表，包含封面、标题、UP主、播放量、点赞数、弹幕数、分区、发布时间等
- **数据统计**: 视频分区分布饼图、Top10播放量柱状图、互动数据总览
- **词云**: 标题词云和分区描述词云，直观展示热门内容关键词

## 📊 数据说明

爬取的Bilibili热门视频数据包含以下字段：
- 视频基本信息：aid, bvid, 标题, 封面, 时长
- UP主信息：UP主名称, UP主mid
- 互动数据：播放量, 弹幕数, 评论数, 收藏数, 投币数, 分享数, 点赞数
- 分类信息：视频分区
- 时间信息：发布时间
