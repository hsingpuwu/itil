from lib.conf import settings
import requests
from ..plugins import get_server_info
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
from lib.auth import gen_key


class BaseHandler:

    def __init__(self):
        self.asset_url = settings.POST_ASSET_URL

    def handler(self):
        """
        收集硬件的信息 汇报给API
        :return:
        """
        raise NotImplementedError('handler() must be Implemented')


class SshAndSaltHandler(BaseHandler):

    def handler(self):
        """
        收集硬件的信息 汇报给API
        :return:
        """
        # 获取要采集信息的主机列表

        ret = requests.get(url=self.asset_url)

        host_lit = ret.json()

        pool = ThreadPoolExecutor(20)

        # 以前 submit 之后就不管了：线程里出的错（主机连不上、服务端报错、上报被拒绝）没有任何提示，
        # 程序照样正常退出。现在等所有主机跑完，把失败的主机和原因打印出来，并以非 0 退出
        future_dict = {pool.submit(self.task, hostname): hostname for hostname in host_lit}
        failed = []
        for future in as_completed(future_dict):
            error = future.exception()
            if error:
                failed.append(future_dict[future])
                print('{} 采集或上报失败：{!r}'.format(future_dict[future], error))
        if failed:
            raise SystemExit(1)

    def task(self, hostname):
        info = get_server_info(self, hostname)
        print('info所有信息收集成功')
        info['action'] = 'update'
        #有init文件即不是首次执行
        # 标记文件是 touch 出来的空文件，cat 它永远是空串；所以判断的是“文件是否存在”
        init_status = self.cmd('test -f /etc/itil/initfinish && echo ok', hostname).decode('utf-8').strip()
        print(init_status)
        if not init_status:
            info['action'] = 'create'

        ctime = time.time()
        print('收集到的信息\n',info)
        ret = requests.post(
            url=self.asset_url,
            params={'key': gen_key(ctime), 'ctime': ctime},
            data=json.dumps(info).encode('utf-8'),

            headers={'content-type': 'application/json'}
        )
        ret.raise_for_status()  # 服务端返回 500 之类时直接报错，不再把整页错误页面打印出来
        print(ret.text)
        ret = ret.json()
        if not ret.get('status'):
            raise Exception('服务端拒绝了这次上报：{}'.format(ret.get('msg')))
        if not init_status and ret.get('status'):
            self.cmd("mkdir /etc/itil ; touch /etc/itil/initfinish", hostname)
