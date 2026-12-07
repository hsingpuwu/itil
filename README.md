# itil使用说明:



repository 数据模型层，

定义资产相关表 api 接收客户端上报数据的 API 

stark 后台组件 

## 运行环境（main 分支）

- Python 3.14（Ubuntu 26.04 自带的 python3 就是 3.14）
- 服务端 autoserver：Django 6.1 + djangorestframework 3.18，见 autoserver/requirements.txt
- 客户端 autoclient：requests（ssh 模式另需 paramiko），见 autoclient/requirements.txt
- 原来的 Django 1.11 版本保留在 master 分支

### 在 Ubuntu 26.04 上运行

系统自带的 python3 不允许直接 pip install（PEP 668），apt 里的 Django 也只有 5.2，所以用 venv 装：

```bash
sudo apt update
sudo apt install -y python3-venv
```

服务端（CMDB）：

```bash
cd autoserver
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 0.0.0.0:8000
```

客户端（采集器）：

```bash
cd autoclient
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
# 按实际环境修改 conf/settings.py 里的 ENGINE、POST_ASSET_URL、SSH_* 等
.venv/bin/python bin/client.py
```

### 以后升级到 Django 6.2 LTS

1. 把 autoserver/requirements.txt 里的 `Django>=6.1,<6.2` 改成 `Django>=6.2,<6.3`，重新执行 `.venv/bin/pip install -r requirements.txt`
2. 把弃用告警当成错误跑一遍，没有报错就说明没用到将被移除的写法：

```bash
.venv/bin/python -W error::DeprecationWarning -W error::PendingDeprecationWarning manage.py check
.venv/bin/python -W error::DeprecationWarning -W error::PendingDeprecationWarning manage.py runserver
```

#==================================================================

2026--11--26

main 分支：升级到 Python 3.14 + Django 6.1（相对 master 的改动）

- url() 换成 re_path()：django.conf.urls.url 在 Django 4.0 被移除，写法和正则都不变
- web/urls.py 增加 app_name：include(..., namespace='web') 从 Django 2.0 起要求被包含的模块声明 app_name
- 模板 {% load staticfiles %} 换成 {% load static %}：Django 3.0 移除
- stark 组件 field.rel 换成 field.remote_field：Django 2.0 移除
- settings 去掉 USE_L10N（Django 5.0 移除），Y-m-d 日期格式改由 autoserver/formats/zh_Hans/formats.py 提供
- settings 增加 DEFAULT_AUTO_FIELD = AutoField：Django 6.0 起默认是 BigAutoField，不固定的话 makemigrations 会要改所有表的主键
- requirements.txt 改成 UTF-8 编码，去掉 pytz（Django 4.0 起用标准库 zoneinfo）
- 客户端：disk.py 的正则改成原始字符串（Python 3.12 起 '\d' 会有 SyntaxWarning）；启动时自动创建 log 目录；新增 requirements.txt
- 客户端 ssh 模式：注释掉 ssh.py 里没被用到的私钥加载（写死的 Windows 路径，在 Linux 上会让每条命令都报错、什么都采不到）

同日修复的旧 bug（和版本无关，master 上同样存在）

采集、上报流程

- ssh 模式只有第一次采集能成功：标记文件 /etc/itil/initfinish 是 touch 出来的空文件，原来用 cat 判断，结果永远为空，每次都按新主机上报，第二次起服务端报主机名唯一约束 500。改成判断文件是否存在
- 新增还是更新，改由服务端按数据库里有没有这台主机来决定：客户端的本地标记（ssh 的 initfinish、agent 的 conf/cert）和数据库对不上时（重建了数据库、标记丢了、上次上报到一半失败），以前会一直 500
- agent 模式在 DEBUG = False 时不可用：cmd 返回的是 str，插件却按 bytes 调 .decode()。改成 cmd 返回 bytes
- API 鉴权：请求超时、key 被重复使用而被拒绝时，返回里的 status 仍是 true（键名拼成了 stauts）
- 浏览器访问 /api/asset/?raw=1 返回 500：接口改成直接返回 JSON，不再走 DRF 的可浏览 API 模板
- 采集或上报失败时没有任何提示、退出码还是 0：ssh 模式现在会打印失败的主机和原因，agent 模式会打印服务端拒绝的原因，并以非 0 退出

采集到的数据（真实机器上，DEBUG = False）

- 多块硬盘只记录最后一块：计数器没有加一
- 硬盘容量只认 G：lsblk 输出 1.8T、512M 这样的容量时整次上报 500。改用 lsblk -b 取字节数，再换算成 GB
- 内存容量被记成 0：Ubuntu 26.04 自带的 dmidecode 3.6 把整 G 的内存写成 "16 GB"，原来只认 MB
- 没有任何变化的上报也会多出一条硬盘变更记录：原来拿新值和 str(旧值) 比较，0 和 '0'、'100' 和 '100.0' 都算变了。改成按字段类型转换后再比较
- 网卡上有同网段的第二个地址（ip addr 里标 secondary）时整次上报 500
- 系统版本带着 /etc/issue 里的 `\n \l`，而且超过了字段长度 16，采集到的主机在后台没法编辑保存：去掉转义符，os_version 加长到 64。新增了迁移 0002，更新代码后要再执行一次 python manage.py migrate

页面

- 首页页脚写死的 "Django 1.11.29 + DRF 3.9.4" 改成显示实际运行的版本
- stark 首页“共 N 个模型”的数字没有显示出来

#==================================================================

2018--12--07

修改密钥路径

修改获取ip地址信息

关闭debug模式

python ./manage.py makemigrations

python ./manage.py migrate



#========================================================= 

2017--05--31

cli:
powershell支持

MegaCli安装教程参考:<https://blog.csdn.net/xinqidian_xiao/article/details/80940306>
