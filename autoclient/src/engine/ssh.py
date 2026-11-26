from .base import SshAndSaltHandler
from lib.conf import settings



class SshHandler(SshAndSaltHandler):

    def cmd(self, command, hostname=None):
        import paramiko

        # 只有密钥登录才需要（和下面注释掉的 pkey=private_key 那一行配套）。现在用的是密码登录，
        # 而这是个 Windows 路径，在 Linux 上文件不存在，留着会让每条命令都抛 FileNotFoundError。
        # private_key = paramiko.RSAKey.from_private_key_file(r'E:\globalconf\keyssh\newrootggzc\id_rsa')

        # 创建SSH对象
        ssh = paramiko.SSHClient()

        # 允许连接不在know_hosts文件中的主机
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        # 连接服务器
        print('开始连接服务器')
        ssh.connect(hostname=hostname, port=settings.SSH_PORT, username=settings.SSH_USER, password=settings.SSH_PWD)
        # ssh.connect(hostname=hostname, port=settings.SSH_PORT, username=settings.SSH_USER, pkey=private_key)
        print('收集完毕')
        # 执行命令
        stdin, stdout, stderr = ssh.exec_command(command)
        # 获取命令结果
        #print(stdin.read(),stderr.read(),stdout.read())
        ret = stdout.read()
       #
        # print(ret)
        ssh.close()

        return ret

