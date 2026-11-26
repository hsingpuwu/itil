#!/usr/bin/env python
# -*- coding:utf-8 -*-

def convert_to_int(value,default=0):

    try:
        result = int(value)
    except Exception as e:
        result = default

    return result

def convert_mb_to_gb(value,default=0):
    # 名字是历史遗留，返回的是 MB 数。新版 dmidecode（Ubuntu 26.04 自带的 3.6 就是）把整 G 的内存
    # 写成 "16 GB" 而不是 "16384 MB"，只去掉 MB 的话转换失败，容量会被记成 0
    try:
        value = value.strip()
        if value.endswith('GB'):
            result = int(value.strip('GB')) * 1024
        else:
            result = int(value.strip('MB'))
    except Exception as e:
        result = default

    return result

def convert_byte_to_gb(value,default=0):
    # lsblk -b 输出的字节数 -> GB

    try:
        result = round(int(value) / 1024 ** 3, 3)
    except Exception as e:
        result = default

    return result