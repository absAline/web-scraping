# Day 11：爬虫部署与调度

## 今日目标
用Scrapyd部署爬虫，配置定时爬取（Cron），实战每日自动爬取，用AI监控爬虫状态。

## 预计耗时
1.5-2小时

## 今日要实现的功能
- [x] 安装和配置Scrapyd
- [x] 用AI生成Scrapyd配置文件
- [x] 部署爬虫到Scrapyd
- [x] 配置定时爬取（Cron/Linux）或Task Scheduler（Windows）
- [x] 实战：每日自动爬取
- [x] 用AI生成监控脚本
- [x] 整理部署笔记

## 详细步骤

### 1. 安装Scrapyd（15分钟）
#### 终端执行：
```bash
pip install scrapyd scrapyd-client
# 验证安装
scrapyd-deploy --version
```

#### 解决安装慢（国内镜像）：
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple scrapyd scrapyd-client
```

### 2. 配置Scrapyd（25分钟）
#### 创建 `scrapyd.conf`（配置文件）：
```ini
[scrapyd]
eggs_dir    = eggs
logs_dir    = logs
items_dir   =
jobs_to_keep = 5
dbs_dir     = dbs
max_proc    = 0
max_proc_per_cpu = 4
finished_to_keep = 100
poll_interval = 5.0
bind_address = 0.0.0.0
http_port   = 6800
debug       = off
runner      = scrapyd.runner
application = scrapyd.app.application
launcher    = scrapyd.launcher
```

#### 用AI生成配置说明：
通义千问 Prompt：
```
请解释Scrapyd配置文件各参数含义，要求：
1. eggs_dir：存放打包的egg文件
2. logs_dir：日志目录
3. bind_address/http_port：访问地址和端口
4. max_proc：最大进程数

请用小白能理解的语言，配生活化例子。
```

### 3. 部署爬虫到Scrapyd（30分钟）
#### 修改项目 `scrapy.cfg`：
```ini
[deploy]
url = http://localhost:6800/
project = myfirst_spider
```

#### 打包和部署：
```bash
cd myfirst_spider
# 打包项目
scrapyd-deploy --build-egg

# 部署到Scrapyd
scrapyd-deploy

# 启动Scrapyd服务（新终端）
scrapyd
```

#### 用AI生成部署脚本：
通义千问 Prompt：
```
请生成Scrapyd部署脚本，要求：
1. 自动打包项目
2. 检查Scrapyd服务是否运行
3. 部署并验证
4. 添加错误处理

请给出完整bash脚本。
```

### 4. 启动爬虫（20分钟）
#### 使用curl启动爬虫：
```bash
# 启动爬虫
curl http://localhost:6800/schedule.json -d project=myfirst_spider -d spider=electronics

# 查看爬虫状态
curl http://localhost:6800/status.json

# 查看爬虫列表
curl http://localhost:6800/listspiders.json?project=myfirst_spider
```

#### 用Python脚本控制爬虫：
创建 `day11/control_crawler.py`：
```python
import requests
import json

SCRAPYD_URL = "http://localhost:6800"

def schedule_spider(project, spider):
    """启动爬虫"""
    url = f"{SCRAPYD_URL}/schedule.json"
    data = {'project': project, 'spider': spider}
    resp = requests.post(url, data=data)
    result = resp.json()
    if result.get('status') == 'ok':
        print(f"✅ 爬虫 {spider} 启动成功，jobid: {result.get('jobid')}")
        return result.get('jobid')
    else:
        print(f"❌ 启动失败：{result}")
        return None

def check_status():
    """检查Scrapyd状态"""
    url = f"{SCRAPYD_URL}/status.json"
    resp = requests.get(url)
    print("Scrapyd状态：")
    print(json.dumps(resp.json(), indent=2))

def list_spiders(project):
    """列出所有爬虫"""
    url = f"{SCRAPYD_URL}/listspiders.json?project={project}"
    resp = requests.get(url)
    print(f"项目 {project} 的爬虫：")
    print(resp.json())

if __name__ == '__main__':
    print("开始控制爬虫...")
    check_status()
    list_spiders('myfirst_spider')
    # schedule_spider('myfirst_spider', 'electronics')
```

### 5. 配置定时爬取（25分钟）
#### Linux/Mac（Cron）：
```bash
# 编辑crontab
crontab -e

# 添加定时任务（每天8点运行）
0 8 * * * curl http://localhost:6800/schedule.json -d project=myfirst_spider -d spider=electronics
```

#### Windows（Task Scheduler）：
1. 打开任务计划程序
2. 创建基本任务
3. 触发器：每天8:00
4. 操作：启动程序
5. 程序：`powershell.exe`
6. 参数：`-Command "Invoke-RestMethod -Uri http://localhost:6800/schedule.json -Method POST -Body 'project=myfirst_spider&spider=electronics'"`

#### 用AI生成定时脚本：
通义千问 Prompt：
```
请生成定时爬取配置，要求：
1. Linux Cron表达式（每天8点、每周一8点）
2. Windows任务计划程序脚本
3. 爬虫启动脚本（含错误处理）
4. 日志记录

请给出完整配置和脚本。
```

### 6. 用AI生成监控脚本（20分钟）
#### 创建 `day11/monitor.py`：
```python
import requests
import time
from datetime import datetime

SCRAPYD_URL = "http://localhost:6800"

def monitor_crawlers():
    """监控爬虫状态"""
    while True:
        try:
            # 获取所有任务
            resp = requests.get(f"{SCRAPYD_URL}/listjobs.json?project=myfirst_spider")
            data = resp.json()
            
            print(f"\n{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - 爬虫监控")
            print(f"运行中：{len(data.get('pending', []))} 个")
            print(f"已完成：{len(data.get('finished', []))} 个")
            
            # 检查运行状态
            for job in data.get('pending', []):
                print(f"  运行中：{job.get('spider')} - {job.get('id')}")
            
            # 每60秒检查一次
            time.sleep(60)
            
        except KeyboardInterrupt:
            print("\n监控停止")
            break
        except Exception as e:
            print(f"监控异常：{e}")
            time.sleep(60)

if __name__ == '__main__':
    print("开始监控爬虫...")
    monitor_crawlers()
```

#### 用Cursor优化监控：
选中代码，按`Cmd+K`，输入："添加邮件告警，爬虫失败时发送通知"

### 7. 整理部署笔记（15分钟）
#### 创建 `day11/部署笔记.md`：
```markdown
# Scrapyd部署学习笔记（Day 11）

## 核心概念
1. **Scrapyd**：Scrapy的守护进程，管理爬虫运行
2. **部署**：将爬虫打包上传到Scrapyd
3. **定时爬取**：使用Cron（Linux）或Task Scheduler（Windows）
4. **监控**：检查爬虫状态、日志、结果

## 部署流程
```
1. 配置scrapy.cfg → 2. 运行scrapyd-deploy → 3. 启动scrapyd服务
→ 4. 使用curl/Python脚本启动爬虫 → 5. 配置定时任务
```

## 常用命令
| 命令 | 作用 |
|------|------|
| `scrapyd` | 启动Scrapyd服务 |
| `scrapyd-deploy` | 部署爬虫 |
| `curl .../schedule.json` | 启动爬虫 |
| `curl .../status.json` | 查看状态 |

## 今日代码
- control_crawler.py：控制爬虫启动/停止
- monitor.py：监控爬虫状态

## AI工具使用记录
- 通义千问：解释Scrapyd配置，生成定时脚本
- Cursor：优化监控代码，添加邮件告警
```

## 今日交付物清单
1. **Scrapyd安装截图** - 终端显示版本号
2. **Scrapyd配置** - scrapyd.conf
3. **部署后的爬虫** - 运行在Scrapyd中
4. **控制脚本** - control_crawler.py
5. **监控脚本** - monitor.py
6. **部署笔记** - 部署笔记.md
7. **AI对话截图** - 通义千问/Claude记录

## AI工具使用技巧
- **Cursor**：选中部署代码，按`Cmd+K`输入"添加错误处理，检查服务状态"
- **通义千问**："生成Scrapyd部署完整指南，含截图说明"
- **Claude API**："基于以下爬虫状态，生成监控报告"

## 常见问题排查
| 问题 | 解决方案 |
|------|----------|
| Scrapyd启动失败 | 检查端口6800是否被占用：`lsof -i:6800` |
| 部署失败 | 检查scrapy.cfg配置，确保url正确 |
| 爬虫无法启动 | 查看Scrapyd日志：`logs/`目录 |
| 定时任务不执行 | 检查Cron表达式，或手动运行测试 |

## 明日预告
明天将进行实战项目：全网价格监控，爬取多平台商品价格，生成比价报告。

---
**今日总结**：（完成后填写）
- Scrapyd安装成功了吗？
- 爬虫部署成功了吗？
- 定时任务配置了吗？

## 实际交付物
| 规划引用 | 实际文件 | 说明 |
|----------|----------|------|
| `scrapyd.conf` | ❌ 未创建 | Scrapyd 配置未实际部署 |
| `control_crawler.py` | ❌ 未创建 | API 控制脚本未实现 |
| `monitor.py` | ❌ 未创建 | 监控脚本未实现 |
| 状态 | ⏳ 待实现 | Scrapyd 安装、部署、定时任务均未完成 |
