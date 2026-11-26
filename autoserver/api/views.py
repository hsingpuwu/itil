from django.shortcuts import render, HttpResponse
from django.http.response import JsonResponse
import json


# Create your views here.
def asset(request):
    # ret = json.loads(request.body.decode('utf-8'))
    # print(ret,type(ret))
    print(request.body)
    print(request.POST)
    return JsonResponse({'code': 200, 'msg': '保存成功'})


from rest_framework.views import APIView
from rest_framework.response import Response

from repository import models
from .service import process_basic, process_disk, process_memory, process_nic


def gen_key(ctime):
    key = "{}|{}".format(KEY, ctime)

    md5 = hashlib.md5()
    md5.update(key.encode('utf-8'))

    return md5.hexdigest()


key_record = {}


class AuthView(APIView):

    def dispatch(self, request, *args, **kwargs):

        if request.method != 'POST':
            # print('AAA')
            return super().dispatch(request, *args, **kwargs)

        ret = {'status': True, 'msg': 'ok'}

        client_key = request.GET.get('key')
        
        now = time.time()
        ctime = request.GET.get('ctime', now)

        server_key = gen_key(ctime, )

        if now - float(ctime) > 2:
            # 时间超时
            ret['status'] = False
            ret['msg'] = '来的有点晚了'
            return JsonResponse(ret)  #没有过dispatch 使用JsonResponse返回 

        if client_key in key_record:
            # 已经使用过验证
            ret['status'] = False
            ret['msg'] = 'key已经被使用了'
            return JsonResponse(ret)

        if client_key != server_key:
            ret['status'] = False
            ret['msg'] = '验证不通过'
            return JsonResponse(ret)

        else:
            key_record[client_key] = ctime
            return super().dispatch(request, *args, **kwargs)



class Asset(AuthView):
    def get(self, request):
        host_list = [
            '192.168.8.131',
            '192.168.8.132',
        ]
        # 浏览器访问渲染文档页；客户端请求（带 ?raw=1 或非 HTML Accept）返回 JSON
        if request.GET.get('raw') == '1' or 'text/html' not in request.META.get('HTTP_ACCEPT', ''):
            # 直接返回 JSON：DRF 的 Response 会按浏览器的 Accept 去选“可浏览 API”模板，这里没装会 500
            return JsonResponse(host_list, safe=False)
        return render(request, 'api/asset_doc.html', {'host_list': host_list})

    def post(self, request):

        info = request.data
        print (request)
        action = info.get('action')

        hostname = info['basic']['data']['hostname']
        print("提交的所有信息",info)
        result = {
            'status': True,
            'hostname': hostname
        }
        # print(info)

        # 新增还是更新，以数据库里有没有这台主机为准。客户端是按本地标记判断的（ssh: /etc/itil/initfinish，
        # agent: conf/cert），标记和数据库对不上时（重建了数据库、标记丢了、上次上报到一半失败……）
        # 照客户端说的做只会一直报 500。上报到一半失败留下的半条数据，也靠这里在下一次上报时补齐
        if action == 'update_host' and not models.Server.objects.filter(hostname=info.get('old_hostname')).exists():
            info.pop('old_hostname', None)  # 老主机名在库里找不到，按新主机名处理
            action = 'update'
        if action in ('create', 'update'):
            action = 'update' if models.Server.objects.filter(hostname=hostname).exists() else 'create'

        if action == 'create':
            # 新增资产信息
            # 新增server
            server_info = {}

            basic = info['basic']['data']
            main_board = info.get('main_board').get('data')
            cpu = info['cpu']['data']
            server_info.update(basic)
            server_info.update(main_board)
            server_info.update(cpu)
            print('#serverinfo#===',server_info)
            server = models.Server.objects.create(**server_info)
            # 新增disk
            disk_info = info.get('disk').get('data')
            disk_obj_list = []
            for disk in disk_info.values():
                disk_obj_list.append(models.Disk(**disk, server=server))
            if disk_obj_list:
                models.Disk.objects.bulk_create(disk_obj_list)

            # 新增memory

            memory_info = info['memory']['data']
            memory_obj_list = []
            for memory in memory_info.values():
                memory_obj_list.append(models.Memory(**memory, server=server))
            if memory_obj_list:
                models.Memory.objects.bulk_create(memory_obj_list)

            # 新增nic
            nic_info = info['nic']['data']
            nic_obj_list = []
            for name, nic in nic_info.items():
                nic_obj_list.append(models.NIC(**nic, name=name, server=server))
            if nic_obj_list:
                models.NIC.objects.bulk_create(nic_obj_list)

        elif action == 'update' or action == 'update_host':
            # 只更新资产信息
            # 更新主机表
            server = process_basic(info)
            process_disk(info, server)
            process_memory(info, server)
            process_nic(info, server)

        return JsonResponse(result)  # 和 get 一样直接返回 JSON，不经过 DRF 的可浏览 API


KEY = 'alkdjwqm'
import hashlib
import time


class Test(APIView):

    def post(self, request):
        ret = {'stauts': True, 'msg': 'ok'}

        client_key = request.GET.get('key')
        ctime = request.GET.get('ctime')
        server_key = gen_key(ctime)

        now = time.time()

        if now - float(ctime) > 2:
            # 时间超时
            ret['stauts'] = False
            ret['msg'] = '来的有点晚了'

        if client_key in key_record:
            # 已经使用过验证
            ret['stauts'] = False
            ret['msg'] = '可以已经被使用了'

        if client_key != server_key:
            ret['stauts'] = False
            ret['msg'] = '验证不通过'

        key_record[client_key] = ctime

        return Response(ret)
